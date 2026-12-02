<!-- METAR_PUBLIC_PORTFOLIO -->

# METAR Weather Controller

### Embedded Systems | IoT | Aviation Weather | Rapid Prototyping

![Software Tests](https://img.shields.io/badge/Software_Tests-21%2F21_Passed-success)
![Hardware](https://img.shields.io/badge/Hardware-Commissioning_Pending-orange)
![Platform](https://img.shields.io/badge/Platform-ESP32-blue)
![Firmware](https://img.shields.io/badge/Firmware-CircuitPython-blue)

## From Customer Request to Engineering Delivery in Under 24 Hours

Developed in response to a real customer request for an affordable, customizable aviation weather map without recurring subscription fees.

Within 24 hours, a comprehensive engineering and software package was delivered covering embedded firmware, system architecture, mechanical design, electrical documentation, simulation, validation, assembly and educational materials.

The custom enclosure has since been physically manufactured using 3D printing.

## Project Objectives

- Provide a subscription-free aviation weather display.
- Initially support 50 configurable airports.
- Retrieve METAR observations through the NOAA Aviation Weather API.
- Display flight categories using individually addressable RGB LEDs.
- Support future expansion through a modular architecture.
- Provide accessible technical and educational documentation.

## Technical Architecture

| Component | Technology |
|---|---|
| Controller | Adafruit Sparkle Motion 6100 |
| Processor | ESP32 |
| Firmware | CircuitPython |
| Weather data | NOAA Aviation Weather API |
| Connectivity | Wi-Fi |
| Display | WS2812B addressable RGB LEDs |
| Initial capacity | 50 airports |
| Dashboard | Browser-based, simulator-hosted |
| Simulation | Python |
| Mechanical design | Custom CAD and 3D printing |
| Documentation | Engineering drawings, BOM and user manuals |

## System Architecture

```mermaid
flowchart TD
    A[NOAA Aviation Weather API] --> B[Wi-Fi / ESP32 Controller]
    B --> C[METAR Processing]
    C --> D[Flight Category Mapping]
    D --> E[Addressable LED Banks]
    E --> F[Physical Aviation Weather Map]
    G[Python Simulator] --> H[Browser Dashboard]
    G --> I[Simulated Airport Weather]
```

## Flight Categories

| Category | LED indication |
|---|---|
| VFR | Green |
| MVFR | Blue |
| IFR | Red |
| LIFR | Magenta |
| Missing or stale data | Off |

## Mechanical Engineering

The custom enclosure was designed using manufacturer-provided component geometry.

Design features include:

- Dedicated PCB mounting provisions.
- Passive ventilation.
- Removable wiring sled.
- Service access for power and USB.
- Separate LED bank connections.
- External mounting tabs.
- Replaceable threaded lid hardware.
- Generic printable enclosure files for public review.

## Prototype Photographs

![Anonymized prototype photograph](11_Portfolio/photos/prototype_angle.jpg)

![Anonymized prototype photograph](11_Portfolio/photos/prototype_top.jpg)

Customer-identifying engraving has been digitally anonymized for public presentation.

## Software Validation

| Metric | Result |
|---|---|
| Automated software tests | 21 passed |
| Recorded software test failures | 0 |
| Physical enclosure manufactured | Yes |
| Hardware-independent simulation | Available |
| Physical electronics commissioning | Pending |
| Electrical and thermal validation | Pending |

Software validation does not constitute physical hardware certification.

## Explore the Repository

| Directory | Contents |
|---|---|
| [Start Here](00_START_HERE/) | Getting started |
| [Requirements](01_Requirements/) | Project requirements |
| [Engineering](02_Engineering/) | Drawings, architecture and price-free BOM |
| [Manufacturer References](03_Manufacturer_References/) | Component references |
| [3D Printing](04_3D_Printing/) | Enclosure and manufacturing files |
| [Firmware](05_Firmware/) | Embedded controller software |
| [Dashboard](06_Dashboard/) | Browser interface |
| [Simulator](07_Simulator/) | Hardware-independent demonstration |
| [Validation](08_Validation/) | Software tests and validation evidence |
| [User Manual](09_User_Manual/) | Assembly and operation |
| [Learning Guide](10_Learning_Guide/) | Educational documentation |
| [Portfolio](11_Portfolio/) | Technical case study |
| [Release Notes](12_Release_Notes/) | Release information |

## Engineering Skills Demonstrated

Embedded software development, API integration, IoT architecture, requirements analysis, electrical system planning, mechanical CAD, additive manufacturing, automated testing, technical documentation and customer-focused product development.

## Current Development Status

The software has been validated in a hardware-independent environment and the physical enclosure has been printed. Final electronics integration, LED output testing and electrical and thermal commissioning remain pending.

This project is intended for supplementary aviation weather visualization, not operational flight planning.

Customer information and private pricing are excluded from this public portfolio.

---

## METAR Weather Controller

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
