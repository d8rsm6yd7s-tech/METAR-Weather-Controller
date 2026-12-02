# Owner’s manual

The METAR map is a supplementary informational display. Use official aviation weather briefings for operational flight planning. This release is software-validated and awaiting physical commissioning. The supplied PLA prints are for unpowered fit tests.

## Start on the computer

Install [Python 3.11 or newer](https://www.python.org/downloads/) if necessary. Extract the entire delivery archive and open a Terminal or PowerShell window in its root.

| System | Standalone simulator |
| --- | --- |
| macOS | `python3 07_Simulator/run.py` |
| Windows | `py -3 07_Simulator/run.py` |

In the development checkout use `06_Simulator/run.py`. Open [the local dashboard](http://127.0.0.1:8765). Keep the terminal open. Stop it with Ctrl+C. If that port is in use, append `--port 8770` and use the address printed in the terminal. The service binds to loopback. The interface adapts to phone and tablet display widths, and the V1.0 server runs on the same computer as the browser. Demo operation needs no internet after Python is installed. Live mode needs internet and an open dashboard.

In **Map configuration**, assign stations in physical DIN order, one airport per row. Start with 25 each in A and B. The sample is a demonstration map across the US. Replace it with the airports and order on your physical map. Empty banks are disabled. Click **Save configuration** to apply edits. Use **Download backup** and **Restore backup** for the simulator. Use **Export device settings** for the board. Export carries the selected operating mode, so review it before installing. The file has blank Wi-Fi values. Save a copy without credentials for sharing. Keep any working copy with credentials private.

## Identify the wires with power removed

Use the Rev C E-101/E-102 drawings for detailed interconnects and the included manufacturer pinout for labels. The conceptual diagram below shows the two separate branch fuses and a shared return. Verify the exact connectors and supplied parts against the BOM before building.

```text
External regulated 5 V supply
           │ low-voltage barrel connection
           ▼
     Sparkle Motion 6100
       ├── VOUT ── branch fuse A ── +5 V ─┐
       ├── GPIO21 ──────────────── DIN ───┤ Bank A, LEDs 1–25
       ├── GND ─────────────────── GND ───┘
       ├── VOUT ── branch fuse B ── +5 V ─┐
       ├── GPIO22 ──────────────── DIN ───┤ Bank B, LEDs 1–25
       └── GND ─────────────────── GND ───┘
```

| Bank | Board output | Signal destination | Power and return |
| --- | --- | --- | --- |
| A | Terminal 21 / SIG1 | First A pixel DIN | Individually protected +5 V and common GND |
| B | Terminal 22 / SIG2 | First B pixel DIN | Individually protected +5 V and common GND |
| C | Terminal 19 / SIG3 | Reserved | Requires protection and harness review |
| D | Level-shifted GPIO23 / D23 pad | Reserved, requires suitable permanent connection | Requires protection and harness review |

Label both ends of each conductor by net and bank. Identify +5 V, GND, DIN and DOUT by markings and continuity checks. Keep the downstream positive branches separate. Do not join GPIO outputs or use a shield as the power return. Secure the cable jacket with strain relief and prevent bare conductors or capacitor leads from touching adjacent metal.

## Print and dry-fit

Start with the original Rev E fit gauge and insert coupon. Use the generic printing notes in `04_3D_Printing`, the three-page Rev D drawings, and the five STL files. Print in millimeters at 100%. Check the gauge against the actual controller, M2 fasteners and plug boots first. Trial-fit inserts with the coupon before installing any in the base. Inspect vent openings, fastener recesses and lid text in the slicer. The Rev E base and sled retain the Rev D design. Use the generic Rev D lid. Leave the enclosure open for wiring checks. Keep the external AC adapter outside the enclosure.

## First-time programming and USB updates

Use the 6100-specific [CircuitPython download page](https://circuitpython.org/board/adafruit_sparkle_motion/) and [Adafruit’s flashing instructions](https://learn.adafruit.com/adafruit-sparkle-motion/install-circuitpython). The project was prepared for CircuitPython 10.3.x and includes matching 10.x library files. Disconnect the LED harness and external barrel supply before USB programming.

1. **macOS** requires a hub and a **USB-A to USB-C data cable** from the hub to the board. Direct USB-C can select power delivery and leave USB serial unavailable. **Windows** uses a USB data connection and the actual COM port. Follow the manufacturer’s driver instructions if the USB serial bridge does not appear.
2. Install the board-specific CircuitPython image over USB serial using Adafruit’s installer and instructions. For manual flashing, follow the board guide’s bootloader and offset steps. Save existing device files first when updating an already configured board.
3. Open the [CircuitPython Code Editor](https://code.circuitpython.org/) in a supported browser and choose **USB**, then connect to the serial device. This classic ESP32 uses serial file transfer and does not appear as a USB disk.
4. Before editing a running board, stop the program with Ctrl+C in the serial console. Copy `code.py` and `metar.py` from the firmware folder to the board filesystem root. Copy the four files inside `lib` into the board’s `/lib`. Keep vendor license files on the computer.
5. Copy `settings.toml.example` as `settings.toml` or use the dashboard export. Configure your local 2.4 GHz Wi-Fi credentials and verify the airport assignments. Wi-Fi needs DNS, HTTPS to aviationweather.gov and UDP 123 for clock synchronization. Make no changes to browser or router security settings. Demo and diagnostic modes are usable without Wi-Fi credentials.
6. Reset and inspect the serial log for firmware version, mode and airport count. Disconnect USB before reconnecting external power and the LED harness, and only do so in a planned bench test after the checks below.
7. For a project firmware update, keep a private backup of the working settings, replace the two Python files and matching libraries together, restore settings, and restart. A normal source update does not require reflashing CircuitPython. V1.0 uses USB updates. A signed wireless update and rollback path was not established for the board’s flash and filesystem.

The dashboard also offers **Connect USB status** in compatible desktop Chromium browsers. Disconnect external DC and the LED harness, close the Code Editor and other serial monitors, then connect USB and choose the controller port. The panel is read-only. Reset once if you need an immediate status line. Disconnect the panel before reopening the USB editor.

## Commissioning checklist

Use a current-limited bench setup under competent supervision before placing the unit into service. Keep the prototype enclosure unpowered. The following checks need the actual board, supply, cable, and pixel variant.

| Stage | Verify and record |
| --- | --- |
| Unpowered | PCB revision and hole fit, insert fit, connector accessibility, strain relief, branch fuse type/rating, continuity and isolation, no short across each 5 V branch, and correct barrel, LED and capacitor polarity. |
| Controller only | Measure the regulated supply voltage before connection, confirm a normal boot and review the serial log. Record flash and heap during an HTTPS poll, file storage, and recovery behavior. |
| Short strip | Use diagnostic mode at low brightness. `METAR_TEST_PIXEL = 0` lights the assigned bank for ten seconds. A 1-based number tests one pixel. Verify the first pixel responds to its own GPIO and colors agree with the strip's channel order. |
| Two banks | Connect one verified branch at a time. Transition from a small load to the planned 25 pixels per bank. Test first/last mapping, Wi-Fi disconnect and power cycling. Record source and far-end voltages, startup peak and steady current per branch. Evaluate fuse coordination with actual cable and component ratings. |
| Thermal | After current and voltage checks, use the intended load and ambient range on a supervised test fixture. Measure adapter exterior, wires, fuse holders, terminals, regulator area and enclosure surfaces at startup and at defined intervals until temperatures stabilize. Stop for unexpected temperature rise, odor, deformation, flicker, resets or overcurrent. Compare measured values against each component and material rating before approving permanent operation. |

## Troubleshooting and care

- **No serial port.** Check the macOS hub and cable requirement, driver, bootloader mode and COM selection. Check whether another editor has the port open.
- **All pixels dark.** Verify config and mode on serial. Check 5 V, ground, DIN direction and whether the poll succeeded. Run an individual diagnostic on a verified short strip.
- **One airport dark.** Check the station ID, age and category. An inactive station can produce no report, and a valid response can omit individual stations.
- **Wrong station or color.** Check the order from DIN and actual GRB wiring. Record the physical pixel index before editing bank settings.
- **Network repeatedly fails.** Check 2.4 GHz access, DNS, clock sync and HTTPS. Give the controller its configured retry interval. Never include passwords in a support log.
- **After a settings error.** Restore the private backup over USB. Power down both the controller and strips before changing physical assignments or shortening a bank. Pixels can retain the last latched frame while independently powered.
- **Maintenance.** Isolate power before cleaning or retightening. Inspect ventilation, cable jackets and loose terminations periodically. Recheck voltage, current and thermal performance after hardware changes.
- **Expansion.** C and D can be configured by moving existing assignments within the 50-airport limit. Before increasing past that limit, requalify peak heap during TLS and JSON parsing, poll timing, update latency, data integrity, power and thermal design.
