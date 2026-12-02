# Engineering record

The November 26 engineering handoff supplied the BOM, drawings, editable Rev D generator, STEP files, Rev D and Rev E STL files, and previous geometry records. Original geometry and file contents were preserved. The public release includes only the generic Rev D lid and corresponding editable source.

| File group | Use |
| --- | --- |
| `BOM_Purchasing.csv and BOM_Other_Materials.csv` | Four columns in each CSV. Review provisional mounting hardware, pigtails, exact part numbers and quantities before ordering. |
| `METAR_Adafruit_Detailed_Blueprints_Rev_C.pdf` | Sheets E-101 and E-102 describe the preliminary wiring, separate 5 V protection branches and return paths. Use Rev D for mechanical dimensions. |
| `Rev_D/` | Precision drawings, M100 reference assembly, component STEP and STL files, and CadQuery 2.8 generator. |
| Generic printing | Five generic printable STL files, mesh checks and printing notes in `04_3D_Printing`. |

The project uses a regulated external 5 V supply through the controller barrel input and two individually protected output-power branches, as shown in Rev C. Check the actual installed components before committing to branch protection, supply headroom, thermal limits or energized enclosure use. The software current estimate excludes the controller and cannot provide electrical protection. Keep mains voltage outside the enclosure.

## Regenerate the Rev D reference geometry

Use a working copy of `Rev_D` to preserve the original exports. Install [CadQuery 2.8](https://cadquery.readthedocs.io/en/latest/installation.html) and ensure DejaVu Sans is available. In that copy create `References` beside `CAD`. Put the included manufacturer `6100 Sparkle Motion.step` and the [official PCB repository ZIP](https://github.com/adafruit/Adafruit-Sparkle-Motion-PCB/archive/refs/heads/main.zip) in `References`. The generator expects the ZIP name `Adafruit-Sparkle-Motion-PCB-main.zip`. For an offline equivalent, ZIP the two unchanged `.brd` files from the included manufacturer folder under that name. Run `python generate_cad.py` from `CAD`. This overwrites the generated files in the working copy. Check the results against the supplied drawings and geometry checks before reuse.

## Mechanical baseline

Board hole centers in board coordinates (mm) are (2.54, 2.54), (48.26, 2.54), (2.54, 30.48), (48.26, 30.48). The enclosure translates these to (8.04, 50.54), (53.76, 50.54), (8.04, 78.48), (53.76, 78.48). Validate the board version and plug clearances with the original fit gauge before printing a complete housing.
