import os
import runpy
import sys
import tomllib
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
FIRMWARE = next(path for path in (ROOT / "04_Firmware", ROOT / "05_Firmware") if path.is_dir())
sys.path.insert(0, str(FIRMWARE))
import metar

NOW = 1_795_000_000
STATIONS = tuple("K{:03d}".format(index) for index in range(50))


def observation(station, category="VFR", observed=NOW):
    return {"icaoId": station, "fltCat": category, "obsTime": observed}


def settings(**overrides):
    values = {"METAR_WIFI_SSID": "test-network", "METAR_WIFI_PASSWORD": "",
              "METAR_AIRPORTS": "KORD, KMDW"}
    values.update(overrides)
    return metar.load_settings(values.get)


class Response:
    def __init__(self, status, payload=None):
        self.status_code = status
        self.payload = payload
        self.closed = False

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.closed = True

    def json(self):
        if isinstance(self.payload, Exception):
            raise self.payload
        return self.payload


class ConfigTests(unittest.TestCase):
    def test_example_uses_blank_credentials_and_valid_settings(self):
        with (FIRMWARE / "settings.toml.example").open("rb") as example:
            values = tomllib.load(example)
        self.assertEqual(values["METAR_WIFI_SSID"], "")
        self.assertEqual(values["METAR_WIFI_PASSWORD"], "")
        with self.assertRaisesRegex(ValueError, "METAR_WIFI_SSID"):
            metar.load_settings(values.get)
        values["METAR_WIFI_SSID"] = "example"
        config = metar.load_config(values.get)
        self.assertEqual(tuple(map(len, config["banks"])), (25, 25, 0, 0))
        self.assertEqual(config["stations"][:3], ("KORD", "KMDW", "KMKE"))
        self.assertEqual((config["interval"], config["max_age"], config["brightness"]), (300, 7200, 15))

    def test_airport_limit_and_normalization(self):
        self.assertEqual(settings(METAR_AIRPORTS=", ".join(STATIONS).lower())[2], STATIONS)
        for invalid in ("", "KORD,kord", "KORD,", "KOR", "KOR&", "Kß12", 123,
                        ",".join(STATIONS + ("K999",))):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                settings(METAR_AIRPORTS=invalid)

    def test_invalid_options(self):
        for field, value in (
            ("METAR_WIFI_PASSWORD", None),
            ("METAR_POLL_SECONDS", 59),
            ("METAR_POLL_SECONDS", "300"),
            ("METAR_MAX_AGE_MINUTES", 361),
            ("METAR_BRIGHTNESS_PERCENT", 0),
            ("METAR_BRIGHTNESS_PERCENT", True),
        ):
            with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, field):
                settings(**{field: value})


class DisplayTests(unittest.TestCase):
    def test_station_order_and_colors(self):
        stations = ("KORD", "KMDW", "KMKE", "KMSN", "KJFK")
        payload = [
            observation("KMSN", "LIFR"), observation("KORD", "VFR"),
            observation("KMKE", "IFR"), observation("KMDW", "MVFR"),
        ]
        reports = metar.latest_reports(payload, stations, NOW)
        self.assertEqual(metar.pixel_frame(stations, reports, NOW, 120), [
            (0, 255, 0), (0, 0, 255), (255, 0, 0), (255, 0, 255), metar.OFF,
        ])

    def test_latest_unknown_stale_and_malformed_observations(self):
        stations = ("KORD", "KMDW", "KMKE")
        payload = [
            None, observation("KORD", "VFR", NOW - 90),
            observation("KORD", "IFR", NOW - 60), observation("KORD", "VFR", NOW - 70),
            observation("KORD", "VFR", NOW + 301), observation("KORD", "VFR", "invalid"),
            observation("KMDW", "VFR", NOW - 120),
            observation("KMKE", "VFR", NOW - 90), observation("KMKE", [], NOW),
            observation("KJFK"),
        ]
        reports = metar.latest_reports(payload, stations, NOW)
        self.assertNotIn("KJFK", reports)
        self.assertEqual(metar.pixel_frame(stations, reports, NOW, 120),
                         [metar.COLORS["IFR"], metar.OFF, metar.OFF])
        self.assertEqual(metar.pixel_frame(stations, reports, NOW + 60, 120), [metar.OFF] * 3)


class PollTests(unittest.TestCase):
    def test_50_airports_in_order_with_bounded_requests(self):
        calls, waits, responses = [], [], []

        def get(url, *, headers, timeout, allow_redirects):
            parsed = urlsplit(url)
            self.assertEqual(parsed.scheme, "https")
            self.assertEqual(parsed.netloc, "aviationweather.gov")
            self.assertEqual(parsed.path, "/api/site/metar")
            self.assertEqual(headers["User-Agent"], "METAR-Controller/" + metar.VERSION)
            self.assertEqual(timeout, 10)
            self.assertFalse(allow_redirects)
            query = parse_qs(parsed.query)
            self.assertEqual(query["format"], ["json"])
            batch = query["ids"][0].split(",")
            calls.append(batch)
            response = Response(200, [observation(station) for station in reversed(batch)])
            responses.append(response)
            return response

        reports, backoff = metar.poll(get, STATIONS, lambda: NOW, waits.append, self.fail)
        self.assertEqual([len(batch) for batch in calls], [10] * 5)
        self.assertEqual(tuple(station for batch in calls for station in batch), STATIONS)
        self.assertEqual(waits, [1] * 4)
        self.assertTrue(all(response.closed for response in responses))
        self.assertEqual(backoff, 0)
        self.assertEqual(metar.pixel_frame(STATIONS, reports, NOW, 120), [metar.COLORS["VFR"]] * 50)

    def test_partial_outage_and_no_data(self):
        responses = [
            Response(200, [observation(STATIONS[0])]),
            OSError("offline"),
            Response(200, ValueError("invalid JSON")),
            Response(200, {"invalid": "shape"}),
            Response(204),
        ]
        queue = iter(responses)

        def get(*args, **kwargs):
            item = next(queue)
            if isinstance(item, Exception):
                raise item
            return item

        logs = []
        reports, backoff = metar.poll(get, STATIONS, lambda: NOW, lambda _: None, logs.append)
        self.assertEqual(list(reports), [STATIONS[0]])
        self.assertEqual(backoff, 0)
        self.assertEqual(len(logs), 3)
        self.assertTrue(all(item.closed for item in responses if isinstance(item, Response)))

    def test_rate_limit_stops_poll(self):
        response = Response(429)
        calls = []

        def get(url, **kwargs):
            calls.append(url)
            return response

        reports, backoff = metar.poll(get, STATIONS, lambda: NOW, self.fail, lambda _: None)
        self.assertEqual(reports, {})
        self.assertEqual(backoff, 300)
        self.assertEqual(len(calls), 1)
        self.assertTrue(response.closed)


class FirmwareTests(unittest.TestCase):
    def test_boot_render_disconnect_and_recover(self):
        frames, attempts, pins = [], [], []
        uptime = 0

        class EndSimulation(BaseException):
            pass

        class Pixels:
            def __init__(self, pin, count, *, brightness, auto_write, pixel_order):
                self.frame = [None] * count
                self.pin = pin
                pins.append(pin)

            def fill(self, color):
                self.frame[:] = [color] * len(self.frame)

            def __setitem__(self, index, color):
                self.frame[index] = color

            def show(self):
                frames.append((self.pin, *self.frame))

        class Radio:
            connected = False

            def connect(self, ssid, password, *, timeout):
                attempts.append(uptime)
                if len(attempts) == 2:
                    raise OSError("simulated outage")
                self.connected = True

        radio = Radio()

        def sleep(seconds):
            nonlocal uptime
            uptime += seconds
            if uptime >= 180:
                raise EndSimulation
            if uptime == 60:
                radio.connected = False

        def get(url, **options):
            return Response(200, [
                observation("KORD", "VFR", NOW + uptime),
                observation("KMDW", "IFR", NOW + uptime),
                observation("KMKE", "MVFR", NOW + uptime),
                observation("KMSN", "LIFR", NOW + uptime),
            ])

        modules = {
            "adafruit_ntp": SimpleNamespace(NTP=lambda *args, **kw: SimpleNamespace(datetime=None)),
            "adafruit_requests": SimpleNamespace(Session=lambda *args: SimpleNamespace(get=get)),
            "board": SimpleNamespace(SIG1=21, SIG2=22, SIG3=19, D23=23),
            "neopixel": SimpleNamespace(NeoPixel=Pixels, GRB="GRB"),
            "rtc": SimpleNamespace(RTC=SimpleNamespace),
            "socketpool": SimpleNamespace(SocketPool=lambda radio: None),
            "ssl": SimpleNamespace(create_default_context=lambda: None),
            "time": SimpleNamespace(monotonic=lambda: uptime, time=lambda: NOW + uptime, sleep=sleep),
            "wifi": SimpleNamespace(radio=radio),
        }
        config = {
            "METAR_WIFI_SSID": "test-network", "METAR_WIFI_PASSWORD": "",
            "METAR_BANK_A": "KORD", "METAR_BANK_B": "KMDW",
            "METAR_BANK_C": "KMKE", "METAR_BANK_D": "KMSN", "METAR_POLL_SECONDS": 60,
        }
        with patch.dict(sys.modules, modules), patch.object(os, "getenv", config.get):
            with patch("builtins.print"), self.assertRaises(EndSimulation):
                runpy.run_path(str(FIRMWARE / "code.py"), run_name="__main__")

        dark = [(pin, metar.OFF) for pin in metar.BANK_PINS]
        lit = list(zip(metar.BANK_PINS, (metar.COLORS[key] for key in ("VFR", "IFR", "MVFR", "LIFR"))))
        self.assertEqual(pins, [21, 22, 19, 23])
        self.assertEqual(attempts, [0, 60, 120])
        self.assertEqual(frames, dark + lit + dark + lit)
