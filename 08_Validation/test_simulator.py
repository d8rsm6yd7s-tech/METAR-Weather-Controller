import json
import sys
import tempfile
import threading
import time
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SIMULATOR = next(path for path in (ROOT / "06_Simulator", ROOT / "07_Simulator") if path.is_dir())
sys.path.insert(0, str(SIMULATOR))
import run as sim
import metar


class SimulatorFixture(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "config.json"
        self.sim = sim.Simulator(self.path)
        self.values = sim.defaults()


class SimulatorTests(SimulatorFixture):
    def test_current_caps_and_four_banks(self):
        values = {**self.values, "METAR_BANK_A": "KORD", "METAR_BANK_B": "KMDW",
                  "METAR_BANK_C": "KMKE", "METAR_BANK_D": "KMSN"}
        self.sim.configure(values)
        state = self.sim.status()
        self.assertEqual([bank["gpio"] for bank in state["banks"]], [21, 22, 19, 23])
        self.assertEqual([bank["leds"][0]["id"] for bank in state["banks"]],
                         ["KORD", "KMDW", "KMKE", "KMSN"])
        capped = {**self.values, "METAR_LED_BUDGET_MA": 200, "METAR_BRIGHTNESS_PERCENT": 100}
        _, config = sim.validate(capped)
        self.assertEqual(metar.output_percent(config), 3)
        self.assertEqual(metar.estimated_current_ma(config), 190)
        for budget in range(200, 3001):
            config["budget"] = budget
            self.assertLessEqual(metar.estimated_current_ma(config), budget)

    def test_persistence_rejects_duplicates_and_secrets(self):
        self.sim.configure({**self.values, "METAR_BRIGHTNESS_PERCENT": 22})
        stored = self.path.read_text()
        restored = sim.Simulator(self.path)
        self.assertEqual(restored.status()["config"]["METAR_BRIGHTNESS_PERCENT"], 22)
        invalid = [
            {**self.values, "METAR_WIFI_PASSWORD": "synthetic-secret"},
            {**self.values, "METAR_BANK_C": "KORD"},
            {**self.values, "METAR_BANK_C": "KZZZ"},
        ]
        for values in invalid:
            with self.assertRaises(ValueError):
                restored.configure(values)
        self.assertEqual(self.path.read_text(), stored)

    def test_scenarios_and_restart(self):
        for scenario, category in (("offline", "Missing"), ("missing", "Missing"),
                                   ("expired", "Expired"), ("normal", "VFR")):
            self.sim.action(scenario)
            state = self.sim.status()
            self.assertTrue(state["simulated"])
            self.assertEqual(state["banks"][0]["leds"][0]["category"], category)
        with patch.object(sim.time, "monotonic", return_value=100):
            self.sim.action("restart")
            self.assertEqual(self.sim.status()["controller"], "Simulated restart")
        with patch.object(sim.time, "monotonic", return_value=103):
            self.assertEqual(self.sim.status()["banks"][0]["leds"][0]["category"], "VFR")

    def test_diagnostic_bank_and_one_pixel(self):
        values = {**self.values, "METAR_MODE": "diagnostic", "METAR_TEST_BANK": "B"}
        for index, expected in ((0, 25), (3, 1)):
            self.sim.configure({**values, "METAR_TEST_PIXEL": index})
            state = self.sim.status()
            a, b, _, _ = state["banks"]
            self.assertEqual(sum(led["rgb"] != metar.OFF for led in a["leds"]), 0)
            self.assertEqual(sum(led["rgb"] != metar.OFF for led in b["leds"]), expected)
            self.assertIsNone(state["last"])

    def test_thunderstorm_token_and_pulse(self):
        now = 1800000000
        rows = [{"icaoId": "KORD", "obsTime": now, "fltCat": "IFR", "wxString": "-TSRA BR"},
                {"icaoId": "KMDW", "obsTime": now, "fltCat": "MVFR", "wxString": "VCTS"},
                {"icaoId": "KMKE", "obsTime": now, "fltCat": "VFR", "wxString": "SHRA"}]
        stations = ("KORD", "KMDW", "KMKE")
        reports = metar.latest_reports(rows, stations, now)
        self.assertEqual(metar.pixel_frame(stations, reports, now, 7200, True),
                         [metar.STORM_COLOR, metar.STORM_COLOR, metar.COLORS["VFR"]])
        self.assertEqual(metar.pixel_frame(stations, reports, now + 7200, 7200, True),
                         [metar.OFF] * 3)

    def test_live_worker_recovers_and_throttles_refresh(self):
        calls = []

        class Response:
            status_code = 200
            def __enter__(self):
                return self
            def __exit__(self, *exc):
                pass
            def json(self):
                return [{"icaoId": "KORD", "obsTime": int(time.time()), "fltCat": "IFR"}]

        def get(*args, **kwargs):
            calls.append(args[0])
            if len(calls) == 1:
                raise OSError("offline")
            return Response()

        self.sim.get = get
        self.sim.configure({**self.values, "METAR_MODE": "live", "METAR_BANK_A": "KORD", "METAR_BANK_B": ""})

        def finished():
            for _ in range(100):
                state = self.sim.status()
                if not state["polling"]:
                    return state
                time.sleep(.01)
            self.fail("Background poll did not finish")

        self.assertEqual(finished()["internet"], "NOAA unreachable")
        self.sim.action("refresh")
        self.assertEqual(finished()["banks"][0]["leds"][0]["category"], "Missing")
        self.assertEqual(len(calls), 1)
        self.sim.provider_ready_at = 0
        state = finished()
        self.assertEqual(state["internet"], "NOAA reachable")
        self.assertEqual(state["banks"][0]["leds"][0]["category"], "IFR")
        self.assertIsInstance(state["last"], int)

    def test_repeated_state_and_configuration_restores(self):
        for _ in range(200):
            state = self.sim.status()
            self.assertEqual(sum(len(bank["leds"]) for bank in state["banks"]), 50)
            self.assertTrue(state["simulated"])


class DashboardHTTPTests(SimulatorFixture):
    # Exercise the transport using actual HTTP, including wrong origins and sensitive fields.
    def test_http_dashboard_and_api(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), sim.handler_for(self.sim)) as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            connection = HTTPConnection("127.0.0.1", server.server_port, timeout=3)

            def request(method, path, body=None, headers=None):
                connection.request(method, path, body, headers or {})
                response = connection.getresponse()
                return response.status, response.read()

            origin = f"http://127.0.0.1:{server.server_port}"
            headers = {"Origin": origin, "Content-Type": "application/json"}
            try:
                self.assertIn(b"METAR Controller", request("GET", "/")[1])
                self.assertEqual(request("GET", "/app.js")[0], 200)
                self.assertEqual(request("GET", "/style.css")[0], 200)
                self.assertEqual(request("GET", "/settings.toml")[0], 404)
                self.assertEqual(request("GET", "/api/state", headers={"Host": "external.test"})[0], 403)
                self.assertEqual(request("POST", "/api/action", '{"action":"offline"}')[0], 403)
                self.assertEqual(request("POST", "/api/action", '{"action":"offline"}', headers)[0], 200)
                status, body = request("GET", "/api/state")
                self.assertEqual(status, 200)
                self.assertEqual(json.loads(body)["internet"], "Simulated outage")
                restored = {**self.values, "METAR_BRIGHTNESS_PERCENT": 5}
                self.assertEqual(request("POST", "/api/config", json.dumps(restored), headers)[0], 200)
                self.assertEqual(json.loads(self.path.read_text()), restored)
                restored["METAR_WIFI_SSID"] = "synthetic-secret"
                self.assertEqual(request("POST", "/api/config", json.dumps(restored), headers)[0], 400)
                self.assertNotIn("synthetic-secret", self.path.read_text())
            finally:
                connection.close()
                server.shutdown()
                worker.join(timeout=3)
