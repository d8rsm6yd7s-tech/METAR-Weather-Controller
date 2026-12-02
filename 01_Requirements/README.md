# METAR Controller V1.0 requirements

| Area | Requirement and acceptance |
| --- | --- |
| Platform | Adafruit Sparkle Motion 6100, CircuitPython 10.3.x, 5 V WS2812B. Two 25-airport banks initially, A GPIO21 and B GPIO22. C GPIO19 and D GPIO23 configurable for expansion. Bench commissioning required. |
| Data | NOAA public METAR JSON over HTTPS, custom User-Agent, ≤10 stations per batch, ≥1 second between batches and ≥60 seconds between polls. Exercise real NOAA connectivity and synthetic failures. |
| Mapping | One unique four-character station ID per pixel, ordered from DIN. Limit at launch is 50 across four independent banks. Verify reassignments and reject duplicates. |
| Weather | Green VFR, blue MVFR, red IFR, magenta LIFR. Missing, invalid or old data goes dark. Optional amber thunderstorm pulse. Verify categories, time limits and invalid data. |
| Reliability | Persistent settings, blank-at-start, continued polling and recovery, diagnostic logs and version, demo and bounded LED tests. Verify source-level behavior and do physical commissioning separately. |
| Electrical | External regulated 5 V and independently protected branches. Software brightness and current estimates supplement electrical protection. Verify calculations on host and ratings, voltages, current and temperatures on the bench. |
| Dashboard | Local and responsive, explicit simulation state, search and labels, map editor, four-bank and weather settings, backup/restore, troubleshooting and USB export. Validate local HTTP and browser behavior. |
| Simulator | Mac and Windows Python launcher, synthetic or live inputs, configurable banks, dimming, simulated misses/expiry/outages/restart and diagnostic operation. |
| Mechanical | Preserve source geometry and hole coordinates, supplied Rev D editable and reference geometry, Rev D generic printable lid. Verify integrity before fit and thermal commissioning. |
| Distribution | One ZIP with code, dependencies, price-free BOM, drawings, printable files, instructions and test evidence. A recipient needs no private repository or personal accounts. |

The display is supplementary and is unsuitable for operational flight planning. The 50-airport ceiling is software-tested. Operation beyond 50 requires new firmware and hardware validation.
