# Manufacturer reference register

| Reference | Location and use |
| --- | --- |
| Sparkle Motion EagleCAD board layouts, schematics, pinout PDF and SVG | The `Adafruit-Sparkle-Motion-PCB` folder contains the unchanged upstream files, attribution and CC BY-SA 3.0 terms. The commit is recorded in `UPSTREAM.txt`. Select the schematic whose revision matches your board. |
| Sparkle Motion mechanical reference | Unchanged Adafruit 6100 F3D, STEP and STL models from the engineering handoff. The MIT license is included. These represent the controller, not printable enclosure parts. [Official CAD source](https://github.com/adafruit/Adafruit_CAD_Parts/tree/main/6100%20Sparkle%20Motion) |
| Adafruit board guide and pinouts | [Online guide](https://learn.adafruit.com/adafruit-sparkle-motion) · [Original PDF](https://cdn-learn.adafruit.com/downloads/pdf/adafruit-sparkle-motion.pdf) · [Official downloads](https://learn.adafruit.com/adafruit-sparkle-motion/downloads) |
| CH343 USB serial bridge | [WCH CH343 datasheet](https://www.wch-ic.com/downloads/CH343DS1_PDF.html) |
| ESP32 module | [Espressif ESP32-PICO-MINI-02/02U datasheet](https://documentation.espressif.com/esp32-pico-mini-02_datasheet_en.pdf). Module flash specifications do not establish the installed board's available storage. The 6100 CircuitPython board target declares 4 MB. |
| Pixel datasheet | Confirm the installed pixel variant and obtain its datasheet before energized commissioning. The handoff does not identify a verified physical WS2812B revision. |

The complete board-guide and datasheet PDFs are linked to their publishers because redistribution terms for those PDF files were not confirmed. The original handoff remains intact. The upstream factory reset binary is available from the [official recovery guide](https://learn.adafruit.com/adafruit-sparkle-motion/factory-reset).
