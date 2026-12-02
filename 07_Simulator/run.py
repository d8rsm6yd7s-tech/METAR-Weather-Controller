"""Loopback-only dashboard and hardware-independent controller."""

import argparse
import json
import sys
import threading
import time
import tomllib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
FIRMWARE = next(path for path in (ROOT / "04_Firmware", ROOT / "05_Firmware") if path.is_dir())
DASHBOARD = next(path for path in (ROOT / "05_Dashboard", ROOT / "06_Dashboard") if path.is_dir())
sys.path.insert(0, str(FIRMWARE))
import metar

FIELDS = {
    **{"METAR_BANK_" + bank: str for bank in metar.BANKS},
    "METAR_MODE": str,
    "METAR_TEST_BANK": str,
    "METAR_TEST_PIXEL": int,
    "METAR_POLL_SECONDS": int,
    "METAR_MAX_AGE_MINUTES": int,
    "METAR_BRIGHTNESS_PERCENT": int,
    "METAR_LED_BUDGET_MA": int,
    "METAR_THUNDERSTORMS": int,
}
SCENARIOS = ("normal", "offline", "missing", "expired")
MAX_CONFIG_BYTES = 8192


def defaults():
    with (FIRMWARE / "settings.toml.example").open("rb") as file:
        example = tomllib.load(file)
    return {**{key: example[key] for key in FIELDS}, "METAR_MODE": "demo"}


def validate(values):
    if not isinstance(values, dict) or values.keys() != FIELDS.keys():
        raise ValueError("Use a complete dashboard configuration backup without credentials.")
    if any(type(values[key]) is not kind for key, kind in FIELDS.items()):
        raise ValueError("Configuration field has the wrong type.")
    result = metar.load_config(values.get)
    normalized = dict(values)
    for bank, stations in zip(metar.BANKS, result["banks"]):
        normalized["METAR_BANK_" + bank] = ",".join(stations)
    return normalized, result


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None


class NOAAResponse:
    def __init__(self, response):
        self.response = response
        self.status_code = response.status
    def __enter__(self):
        return self
    def __exit__(self, *exc):
        self.response.close()
    def json(self):
        body = self.response.read(128 * 1024 + 1)
        if len(body) > 128 * 1024:
            raise ValueError("Unexpected response size")
        return json.loads(body)


def noaa_get(url, *, headers, timeout, allow_redirects):
    try:
        return NOAAResponse(build_opener(NoRedirect).open(Request(url, headers=headers), timeout=timeout))
    except HTTPError as error:
        return NOAAResponse(error)


class Simulator:
    def __init__(self, path, get=noaa_get):
        self.path = path
        self.get = get
        self.lock = threading.Lock()
        self.generation = 0
        self.busy = False
        self.ready_at = 0
        self.provider_ready_at = 0
        self.next_poll = 0
        self.last_ok = None
        self.reports = {}
        self.scenario = "normal"
        self.internet = "Unchecked"
        self.logs = []
        self.values, self.config = validate(defaults())
        if path.exists():
            try:
                self.values, self.config = validate(json.loads(path.read_bytes()[:MAX_CONFIG_BYTES]))
            except (OSError, ValueError):
                self.logs = ["Saved configuration could not be loaded. Sample defaults are active."]

    def configure(self, values):
        normalized, config = validate(values)
        with self.lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp = self.path.with_suffix(".tmp")
            temp.write_text(json.dumps(normalized, indent=2), encoding="utf-8")
            temp.replace(self.path)
            old = self.config
            self.values, self.config = normalized, config
            if (old["mode"], old["stations"]) != (config["mode"], config["stations"]):
                self.reset()

    def reset(self):
        self.generation += 1
        self.reports = {}
        self.last_ok = None
        self.next_poll = 0
        self.internet = "Unchecked"
        self.logs = []

    def action(self, action):
        with self.lock:
            if action in SCENARIOS:
                self.scenario = action
                self.reset()
            elif action == "restart":
                self.reset()
                self.ready_at = time.monotonic() + 2
            elif action == "refresh":
                self.next_poll = 0
            else:
                raise ValueError("Unknown simulator action.")

    def run_poll(self, stations, generation):
        statuses, logs = [], []
        reports, backoff = {}, 0

        def get(*args, **kwargs):
            response = self.get(*args, **kwargs)
            statuses.append(response.status_code)
            return response

        try:
            reports, backoff = metar.poll(get, stations, time.time, time.sleep, logs.append)
        except Exception as error:
            logs.append("Live poll interrupted ({})".format(type(error).__name__))
        finally:
            with self.lock:
                now = time.monotonic()
                success = bool(reports) or (204 in statuses and not logs) or (200 in statuses and not logs)
                self.provider_ready_at = now + max(60, backoff)
                if generation == self.generation:
                    self.reports = reports
                    if success:
                        self.last_ok = int(time.time())
                    self.internet = "NOAA reachable" if statuses else "NOAA unreachable"
                    self.logs = logs[-8:]
                    self.next_poll = now + max(self.config["interval"], backoff)
                self.busy = False

    def status(self):
        with self.lock:
            now = int(time.time())
            timer = time.monotonic()
            config = self.config
            mode = config["mode"]
            stations = config["stations"]
            restarting = timer < self.ready_at
            online = self.scenario != "offline"
            simulated = mode == "demo" or self.scenario != "normal"
            if (mode == "live" and not simulated and not restarting and not self.busy
                    and timer >= max(self.next_poll, self.provider_ready_at)):
                self.busy = True
                threading.Thread(target=self.run_poll, args=(stations, self.generation),
                                 daemon=True).start()
            reports = self.reports
            if simulated:
                reports = metar.demo_reports(stations, now, self.scenario, config["max_age"])
            if restarting or not online or mode == "diagnostic":
                reports = {}

            weather = metar.pixel_frame(stations, reports, now, config["max_age"])
            frame = metar.pixel_frame(stations, reports, now, config["max_age"],
                                      config["storm"] and now % 5 == 0)
            if mode == "diagnostic" and not restarting:
                frame = metar.diagnostic_frame(config)
            categories = {color: name for name, color in metar.COLORS.items()}
            banks = []
            index = 0
            for name, pin, group in zip(metar.BANKS, metar.BANK_PINS, config["banks"]):
                leds = []
                for pixel, station in enumerate(group, 1):
                    category = categories.get(weather[index])
                    report = reports.get(station)
                    leds.append({"id": station, "pixel": pixel, "rgb": frame[index],
                                 "category": category or ("Expired" if report and now - report[0] >= config["max_age"]
                                                          else "Unknown" if report else "Missing"),
                                 "storm": bool(category and report[2])})
                    index += 1
                banks.append({"name": name, "gpio": pin, "leds": leds})
            return {
                "config": self.values, "version": metar.VERSION, "banks": banks,
                "scenario": self.scenario, "simulated": simulated or mode == "diagnostic",
                "controller": "Simulated restart" if restarting else "Simulator online",
                "internet": ("Simulated outage" if not online else "Simulation (no internet used)"
                             if simulated or mode == "diagnostic" else self.internet),
                "last": self.last_ok if not simulated and mode == "live" else None,
                "next": max(0, int(max(self.next_poll, self.provider_ready_at) - timer))
                        if mode == "live" and not simulated and not self.busy else None,
                "polling": self.busy and mode == "live" and not simulated,
                "brightness": metar.output_percent(config), "current": metar.estimated_current_ma(config),
                "logs": self.logs,
            }


def handler_for(simulator):
    files = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
             "/style.css": ("style.css", "text/css"), "/device.js": ("device.js", "text/javascript")}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def allowed(self):
            port = self.server.server_port
            return self.headers.get("Host") in (f"127.0.0.1:{port}", f"localhost:{port}")

        def send(self, data, kind="application/json", status=200):
            self.send_response(status)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy",
                             "default-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers()
            self.wfile.write(data)

        def result(self, value, status=200):
            self.send(json.dumps(value).encode(), status=status)

        def do_GET(self):
            if not self.allowed():
                return self.result({"error": "Use the local dashboard address."}, 403)
            if self.path == "/api/state":
                return self.result(simulator.status())
            if self.path in files:
                name, kind = files[self.path]
                return self.send((DASHBOARD / name).read_bytes(), kind)
            self.result({"error": "Page not found."}, 404)

        def do_POST(self):
            origin = "http://" + str(self.headers.get("Host"))
            if not self.allowed() or self.headers.get("Origin") != origin:
                return self.result({"error": "Local dashboard origin required."}, 403)
            if self.headers.get_content_type() != "application/json":
                return self.result({"error": "JSON required."}, 415)
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= MAX_CONFIG_BYTES:
                    raise ValueError("Unexpected request size.")
                data = json.loads(self.rfile.read(size))
                if self.path == "/api/config":
                    simulator.configure(data)
                elif self.path == "/api/action" and isinstance(data, dict):
                    simulator.action(data.get("action"))
                else:
                    return self.result({"error": "Endpoint not found."}, 404)
            except (ValueError, TypeError) as error:
                return self.result({"error": str(error)}, 400)
            except OSError:
                return self.result({"error": "Could not save the local configuration."}, 500)
            self.result({"ok": True})

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--config", type=Path, default=Path.home() / ".metar-controller-v1.json")
    args = parser.parse_args()
    simulator = Simulator(args.config)
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler_for(simulator)) as server:
        print(f"Open http://127.0.0.1:{server.server_port} in your browser. Press Ctrl+C to stop.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
