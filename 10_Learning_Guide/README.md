# How the METAR map works

## Follow one weather report

Airports and weather stations collect wind, visibility, cloud, temperature and other observations using sensors and, at some sites, human observations or augmentation. A METAR is a coded observation for a station at a particular UTC time. Routine reports are often hourly. A SPECI is a special observation when conditions warrant one. The map displays observations, which describe past measurements. A forecast such as a TAF is a different product.

Read this simplified example as training data: `KORD 261453Z 28012KT 8SM BKN025 04/M02 A3012`. The station is Chicago O’Hare, the report time is day 26 at 14:53 UTC, wind is from 280° at 12 knots, visibility is eight statute miles, and the broken cloud layer is at 2,500 feet above the station. The temperature is 4 °C and dew point is −2 °C. The final group is an altimeter setting. A low ceiling or poor visibility can determine the flight category. The map uses NOAA’s supplied category.

| Code | Name | Pixel color |
| --- | --- | --- |
| VFR | Visual Flight Rules | Green |
| MVFR | Marginal Visual Flight Rules | Blue |
| IFR | Instrument Flight Rules | Red |
| LIFR | Low Instrument Flight Rules | Magenta |

## From the web to the LEDs

```text
Airport observation → NOAA public API → HTTPS response → shared METAR logic
                                                             │
                            ┌────────────────────────────────┴─────────────────────┐
                            ▼                                                      ▼
                 Sparkle Motion firmware                            Python simulator + browser
                 Four physical GPIO banks                           Four virtual LED banks
```

1. **Wi-Fi and time.** The ESP32 joins a local 2.4 GHz access point. The router provides network access. DNS looks up the NOAA server. NTP sets the board’s UTC clock so it can compare report timestamps with the current time.
2. **HTTPS and JSON.** The firmware asks NOAA’s Aviation Weather Center for up to ten station IDs per request. It reads the station ID, observation timestamp, category and reported weather field. The software spaces the requests and waits between polls. An HTTP 204 carries no recent data. HTTP 429 means the service asked it to slow down. An amber pulse can indicate a TS or VCTS token in the observation. This does not show every storm around an airport. [NOAA Data API](https://aviationweather.gov/data/api/)
3. **The microcontroller.** The ESP32 is a small computer with RAM, flash storage, Wi-Fi and general-purpose input/output pins (GPIO). Its flash contains CircuitPython and the saved files. `code.py` starts at boot. It clears the configured outputs, then connects and restarts polling when needed. `metar.py` validates the map and decides how to interpret weather.
4. **Addressable LEDs.** The first WS2812B receives a stream of color values and consumes its own value. It passes the remaining stream downstream. Pixel 1 is nearest DIN. The GPIO carries only data. The low-voltage power supply and ground carry the current. A string with incorrect direction or wiring can stay dark even with valid weather.
5. **Electrical protection.** An overload or wiring fault can heat a cable or connector. Separate branch protection limits the effects of a fault, and wire size and fuses must be reviewed together. The capacitor at the bank input helps with transient load changes. Software brightness limits normal commands. Fuses and sound electrical design protect against faults.
6. **Browser dashboard.** The browser requests small JSON state updates from a local Python process. That process uses the same validation, age checks, mapping and color rules as the device. It can inject a missing report, expired observation or network outage, then restart the virtual controller to demonstrate recovery. It handles only the simulator and exports settings to transfer over USB.

## Try this in the simulator

1. Start in **Demonstration** mode. Locate KORD with airport search and write down its bank, pixel and category.
2. Move KORD between banks without duplicating it. Save and observe that the first pixel in a bank always corresponds to the first row in that bank.
3. Pick the **Expired reports** scenario and locate an expired observation. The dashboard retains a written reason while the lamp goes dark. Compare with **Network interruption** and restore **Normal**.
4. Enter **LED diagnostic** for one bank, then one pixel. Notice that the simulator can test the mapping using synthetic signals without weather or Wi-Fi configuration.
5. Increase requested brightness while lowering the LED budget. The effective value drops because the software assumes all configured pixels could request full RGB at once. The model reserves 2 mA idle and 60 mA full RGB per pixel before scaling. On a physical system the controller and wiring must be measured separately.
6. Download a backup, change a setting, restore the backup, and export device settings. Observe that the browser has no fields for Wi-Fi credentials.

## Keep exploring

Read the owner’s manual for USB installation, maintenance, recovery and expanding within the verified software limit. Check the engineering package for the power and wiring drawings before working on hardware. A dark LED can mean missing or stale data. Use the official weather products when making flight decisions.
