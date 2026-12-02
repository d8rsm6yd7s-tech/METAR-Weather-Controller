METAR / Adafruit 6100 - Rev D precision-fit mechanical development package
2026-11-25 | Unpowered fit-test release only

START HERE
1. Open METAR_Rev_D_Precision_Enclosure_Drawings.pdf.
2. Print CAD/M106_Board_Fit_Gauge.stl in PLA and check actual PCB, USB and barrel plugs, then check insert coupon M105. Do not energize the gauge or enclosure until electrical and thermal validation.
3. The complete M100_Assembly.step contains the supplied manufacturer board in position. Do not print this assembly. The separately exported M101, M102, M104, M105, M106 STL files are the printable parts. M103 adjustable sled is obsolete.
4. M101 base and M102 lid retain 190 x 135 mm footprint (159 mm including mounting ears) and nominal 51 mm assembled height. This preserves wiring space; additional harness component solids were not supplied, so the housing has not been reduced.
5. Four candidate M2 x 12 nylon screws and matching nuts are NEW (not in Rev B purchasing BOM). Check head height <=1.6 mm, diameter <=4.5 mm, thread engagement and fit. Do not use M3 screws through the 2.5 mm PCB holes. M3 screws remain for enclosure hardware only. Existing insert pilot dimensions remain provisional. Use fit coupon and verify insert suitability for chosen filament.
6. Rev C electrical drawings remain design references; Rev D mechanical drawings and CAD supersede Rev C mechanical content. Retain two fused 25-LED banks; initial 5 V supply only, no simultaneous external DC and USB during programming, disconnect LED harness for USB programming. Verify exact pixel variant and actual fuse/current/voltage/temperature data before release. GPIO21/22 initial, 19 and 23 reserved; fourth channel needs soldered breakout and expansion power review.
7. The provided board guide describes the assembled board as 4 MB flash while the module datasheet describes 8 MB; verify actual installed flash via esptool before choosing OTA partitions. On Mac use hub and USB-A to USB-C data cable as vendor guide specifies.

VALIDATION
Both EagleCAD files and STEP board agree on 50.800 x 33.147 mm board, 45.72 x 27.94 pitch, four 2.50 mm holes. CAD generated valid solids and watertight single-component STL meshes. Intersection checks cover modeled printed components and vendor geometry, not actual fasteners, cables, plug boots, connectors or power-distribution hardware. Physical revision, dimensions and fit, printing, thermal and electrical verification remain pending. PLA is authorized only for unpowered fit tests at this stage. No safety certification or energized release.

Reference files are vendor materials, retained separately for engineering reference; respect their original licenses and attribution. Earlier reference register and BOM are historical, not a current purchasing release. Public portfolio distribution should link to vendor sources rather than republish vendor documentation unless license permits.
