# METAR Controller V1.0 release notes

V1.0 adds four independently configured banks, brightness budgeting, reported-thunderstorm indication, demo and diagnostic modes, and a standalone dashboard/simulator with shared weather logic. The included sample has 25 entries each in A/B and reserves C/D. Existing single-bank settings using `METAR_AIRPORTS` still use GPIO21 when the four bank keys are absent.

The simulator and dashboard need Python 3.11+ and a browser. They have no third-party Python or frontend packages. The physical device requires the [board-specific CircuitPython image](https://circuitpython.org/board/adafruit_sparkle_motion/), which is obtained directly from the manufacturer. The exact library versions and licenses are included alongside the compiled dependencies. CAD regenerating is optional and needs CadQuery and a local font. The delivered STEP and STL files are ready for viewing and slicer import.

The physical controller is serviced by USB. The local dashboard operates the virtual controller and exports device settings. Hardware monitoring uses the USB serial console or the read-only browser USB panel on supported desktops. Browser-to-board monitoring still needs a physical test. The responsive interface was checked at handset, tablet and desktop widths. With the loopback server, users open the browser on the same computer that runs Python.

The public package substitutes the original generic Rev D printable lid for the private personalized lid. The editable enclosure generator and STEP assembly are Rev D. The complete manufacturer guide and datasheets are available from publisher links. Only an unpowered fit-test PLA build is authorized by the engineering record.

**Status** — Software-validated and awaiting physical hardware commissioning. There is no measured current, temperature, ESP32 heap, or large-map hardware capacity claim. The application is a supplementary weather display.
