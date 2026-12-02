# V1.0 validation record

Run from the extracted release with `python3 -m unittest discover -s 08_Validation -v` on macOS or `py -3 -m unittest discover -s 08_Validation -v` on Windows. In the development checkout, the folder is `07_Validation`. The HTTP test binds a temporary loopback port. The suite needs Python 3.11+ and no third-party packages or internet.

## Historical results on November 26, 2026 (original private baseline)

| Check | Actual result | What it establishes |
| --- | --- | --- |
| Automated host suite, macOS Python 3.13.16 | 21 passed, 0 failed | Configuration validation, legacy input, 50-station polling, four mocked GPIO outputs, weather colors and freshness, reported thunderstorm, missing data, throttling, outages and recovery, current budgeting, local HTTP, persistence, and protected backup inputs. |
| Simulator live NOAA check | 49 usable reports of 50 configured stations, in five batches. Successful timestamp, next-poll countdown, and no poll errors. | Live HTTPS, response schema and classification through the simulator. An absent report is an expected service outcome. |
| Dashboard in Chromium-based browser | Airport search, outage, expiry, restart, interactive brightness/save, and individual diagnostics passed. At widths 390, 768 and 1280 CSS px the four bank cards were visible in the document with no horizontal overflow. | Browser interaction and responsive layout. Windows and actual phone/tablet devices were not available for execution. |
| USB monitor | Mock split serial reads, status parsing and connection cleanup passed. JavaScript syntax checked for both dashboard scripts. | Browser-side logic only. Physical USB selection and connection still need validation. |
| Repeat-run simulator check | 200 consecutive simulated state snapshots reported the expected 50 assignments. | Repeatable host state handling. This was not an extended live hardware soak. |
| Engineering archive checks | All 34 handoff digests matched the supplied archive's checksum inventory. All 27 included project/board-model originals match their source digests. Both vendor board layouts have the exact four specified hole centers. | Source preservation and mounting coordinate agreement. |
| Rev E print meshes | All five binary STL files had consistent edge orientation, closed topology, one connected component and extents within 0.05 mm of the supplied record. | Digital mesh verification. No prints, material qualifications or actual fits were tested. |
| BOM and drawings | One workbook with two visible four-column tabs (19 items total). No formulas, external links, comments or price fields found. The original 8-page Rev C and 3-page Rev D PDFs opened, with wiring and mount drawings rendered and checked. | Release references and price-free workbook structure. Exact ratings and part availability still need physical verification. |
| Firmware deployment footprint | 26,632 bytes for the project Python source and four versioned compiled libraries combined, excluding settings and the board image. | Measured file sizes only. Peak ESP32 heap, filesystem free space and USB deployment remain unmeasured. |

The manufacturer documentation and CircuitPython source identify GPIO21, GPIO22, GPIO19 and GPIO23 as the outputs used. The 6100 board build declares 4 MB flash. Those are documented specifications. Simulated startup and reconnect testing used mocked peripherals.

## Physical release gates

- Verify actual board revision, flash, boot, software installation, TLS heap headroom and sustained network and power-loss recovery.
- Measure actual LED variant, timing and GRB order, current, far-end voltages, branch protection, inrush and thermal behavior. Check USB monitor behavior with the hardware safely isolated from external power and LEDs.
- Verify fit with the M2 hardware, harness, grommets and installed plug boots. Check print orientation and enclosure material before service.
- Confirm reliable operation with both 25-pixel banks before approving any expansion or permanent installation.
- Requalify firmware and electrical capacity before raising the 50-airport release limit. Wireless updates have no validated rollback path and are excluded from V1.0.

## Public-copy validation — December 1, 2026

All 21 automated host tests passed (0 failures, 0 errors) in the public export. The engineering tests were updated to use the public 28-file SHA-256 inventory, generic Rev D lid and four-column CSV BOM. Firmware, dashboard and simulator source are unchanged. This run did not repeat the live NOAA query, browser manual checks or hardware tests. The enclosure was physically printed, but hardware fit, electrical and thermal qualification are still pending.
