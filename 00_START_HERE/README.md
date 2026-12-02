# Start here — METAR Controller V1.0

**Software-validated. Physical hardware commissioning pending.** This display is for supplementary information. Use official weather briefings for operational flight planning.

Extract the entire ZIP before opening files. You do not need Git, a private repository, a paid service, or the sender’s accounts.

1. Try the software without hardware. Install [Python 3.11 or newer](https://www.python.org/downloads/). In Terminal or PowerShell, change to the extracted folder and run `python3 07_Simulator/run.py` (macOS) or `py -3 07_Simulator/run.py` (Windows). Open the printed address, usually [127.0.0.1:8765](http://127.0.0.1:8765). Demonstration is the default and uses synthetic data. Keep the terminal open.
2. Read the [owner’s manual](../09_User_Manual/README.md) before using the physical controller. The [learning guide](../10_Learning_Guide/README.md) explains how the weather data, controller and LEDs fit together.
3. Use the [engineering record](../02_Engineering/README.md), the price-free BOM and the two drawing PDFs to identify parts and wiring. The [printing instructions](../04_3D_Printing/PRINTING.txt) cover the original print files and unpowered fit tests.
4. Use the [firmware files](../05_Firmware/) and the manual’s USB procedure when the board arrives. Install the board-specific CircuitPython image from the manufacturer’s download page. Copy the four included libraries. Add Wi-Fi credentials privately on the controller.
5. Review the [validation evidence](../08_Validation/README.md) and complete the electrical, signaling and thermal bench checks before service.

The [release notes](../12_Release_Notes/README.md) explain the scope and download references. The [portfolio demonstration](../11_Portfolio/README.md) can be shown entirely in simulation.
