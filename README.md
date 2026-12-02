# METAR Weather Controller

**Customer-focused rapid prototyping · embedded systems · aviation weather · mechanical CAD**

An independent aviation-weather display project built around the Adafruit Sparkle Motion 6100 (ESP32), CircuitPython and 5 V addressable WS2812B pixels. The initial design supports 50 sample airport assignments across two banks and reserves two additional data channels. A standalone engineering and software package was delivered within 24 hours of the initial request; physical enclosure printing followed. This is a prototype, not a commissioned flight-weather instrument.

![Printed enclosure; customer name redacted](11_Portfolio/photos/prototype_top.jpg)

## Try the simulator

Python 3.11+; no third-party host dependencies. From the repository root:

```sh
python3 07_Simulator/run.py
```

On Windows use `py -3 07_Simulator/run.py`. Open the displayed loopback URL, normally http://127.0.0.1:8765. Demo mode uses synthetic observations. Live mode queries NOAA. The browser dashboard controls the simulator and exports device settings; it is not hosted by the ESP32.

## Architecture

```mermaid
flowchart LR
    NOAA[NOAA Aviation Weather API] --> Parser[Shared METAR parser / freshness logic]
    Parser --> ESP[ESP32 / CircuitPython firmware]
    ESP --> LED[Four data channels / 50-airport release limit]
    Parser --> Sim[Local Python simulator]
    Sim <--> UI[Browser dashboard]
```

| Area | Contents |
|---|---|
| [Requirements](01_Requirements/README.md) | Scope and constraints |
| [Engineering](02_Engineering/README.md) | Price-free BOM, electrical drawings, generic Rev D CAD |
| [Manufacturer references](03_Manufacturer_References/README.md) | Upstream models, PCB files and attribution |
| [Printing](04_3D_Printing/PRINTING.txt) | Generic enclosure STL files and fit-test instructions |
| [Firmware](05_Firmware/) | CircuitPython source, example settings, licensed libraries |
| [Dashboard](06_Dashboard/) and [simulator](07_Simulator/) | Local demo, configuration and diagnostics |
| [Validation](08_Validation/README.md) | Historical and public-copy test evidence |
| [Manual](09_User_Manual/README.md) / [learning guide](10_Learning_Guide/README.md) | Setup, architecture, commissioning gates |
| [Case study](11_Portfolio/README.md) | Technical decisions and demonstration |

## Validation and limits

Run `python3 -m unittest discover -s 08_Validation -v` (Windows: `py -3 ...`). The original release recorded 21 passing host tests and 49 usable live NOAA reports for 50 requested airports. Physical firmware deployment, LED output, power, thermal and long-duration operation remain unverified. The printed enclosure is an unpowered prototype; confirm actual fit, insert retention, branch protection and thermal behavior before energizing. The 50-airport software cap is intentional. Updates are via USB, not validated OTA.

This is supplemental weather information only. Use official aviation weather briefings for operational decisions.

## Privacy and licensing

This is a fresh portfolio export, not a copy of private Git history. The customer-specific lid is excluded; generic Rev D geometry is included. Photos are original prototype photographs with the customer name covered by a visible privacy label. No price or employee purchasing data is included. Third-party materials retain their original licenses. No new open-source license has been selected for original project work; public visibility is not a license grant. Review publication permission before making this repository public.
