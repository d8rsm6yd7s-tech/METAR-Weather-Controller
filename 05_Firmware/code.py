"""CircuitPython entry point for Adafruit Sparkle Motion (6100)."""

import json
import os
import ssl
import time

import adafruit_ntp
import adafruit_requests
import board
import neopixel
import rtc
import socketpool
import wifi

from metar import (
    OFF, VERSION, demo_reports, diagnostic_frame, load_config, output_percent,
    pixel_frame, poll, wifi_settings,
)

CLOCK_RESYNC_SECONDS = 6 * 60 * 60
PIN_NAMES = ("SIG1", "SIG2", "SIG3", "D23")


def show_frame(outputs, frame):
    start = 0
    for pixels, count in outputs:
        for index in range(count):
            pixels[index] = frame[start + index]
        pixels.show()
        start += count


def emit_status(mode, count, connected, reports, delay):
    print("METAR_STATUS " + json.dumps({
        "version": VERSION, "mode": mode, "configured": count,
        "wifi": connected, "received": reports, "next_in": delay,
    }))


def main():
    try:
        config = load_config(os.getenv)
    except (ValueError, TypeError) as error:
        print("Invalid METAR settings:", error)
        return

    stations = config["stations"]
    outputs = []
    brightness = output_percent(config) / 100
    for pin, bank in zip(PIN_NAMES, config["banks"]):
        if bank:
            pixels = neopixel.NeoPixel(
                getattr(board, pin), len(bank), brightness=brightness,
                auto_write=False, pixel_order=neopixel.GRB,
            )
            pixels.fill(OFF)
            pixels.show()
            outputs.append((pixels, len(bank)))
    shown = [OFF] * len(stations)
    mode = config["mode"]
    print("METAR Controller {} | {} | {} airports".format(VERSION, mode.upper(), len(stations)))
    emit_status(mode, len(stations), False, 0, None)

    if mode == "diagnostic":
        print("LED DIAGNOSTIC | 10 seconds")
        try:
            show_frame(outputs, diagnostic_frame(config))
            time.sleep(10)
        finally:
            show_frame(outputs, shown)
        return

    if mode == "demo":
        print("DEMONSTRATION | synthetic weather")
        reports = demo_reports(stations, 1)
        try:
            while True:
                frame = pixel_frame(stations, reports, 1, config["max_age"],
                                    config["storm"] and int(time.monotonic()) % 5 == 0)
                if frame != shown:
                    show_frame(outputs, frame)
                    shown = frame
                time.sleep(1)
        finally:
            show_frame(outputs, [OFF] * len(stations))

    try:
        ssid, password = wifi_settings(os.getenv)
    except ValueError as error:
        print("Wi-Fi setup required:", error)
        return

    pool = socketpool.SocketPool(wifi.radio)
    session = adafruit_requests.Session(pool, ssl.create_default_context())
    ntp = adafruit_ntp.NTP(pool, socket_timeout=2)

    def get(url, **options):
        try:
            return session.get(url, **options)
        except adafruit_requests.OutOfRetries as error:
            raise OSError("METAR request retries exhausted") from error

    last_sync = None
    reports = {}
    while True:
        backoff = 0
        try:
            if not wifi.radio.connected:
                wifi.radio.connect(ssid, password, timeout=15)
            if last_sync is None or time.monotonic() - last_sync >= CLOCK_RESYNC_SECONDS:
                rtc.RTC().datetime = ntp.datetime
                last_sync = time.monotonic()
            reports, backoff = poll(get, stations, time.time, time.sleep, print)
            print("Received observations for {}/{} airports".format(len(reports), len(stations)))
        except (OSError, RuntimeError, ValueError, ArithmeticError) as error:
            reports = {}
            print("Wi-Fi or clock synchronization failed ({})".format(type(error).__name__))

        delay = max(config["interval"], backoff)
        emit_status(mode, len(stations), wifi.radio.connected, len(reports), delay)
        deadline = time.monotonic() + delay
        while True:
            frame = pixel_frame(stations, reports, time.time(), config["max_age"],
                                config["storm"] and int(time.monotonic()) % 5 == 0)
            if frame != shown:
                show_frame(outputs, frame)
                shown = frame
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            time.sleep(min(1, remaining))


main()
