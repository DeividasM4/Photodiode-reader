# Photodiode reader • PLA case v1

![Assembled case, board and tray](preview.jpg)

The cover measures 82 × 82 mm. The assembled case measures 116 × 82 × 22 mm including the ears, with BNC tips at 24.095 mm. USB points along +Y. The PCB underside sits at Z = 8 mm. Both STEP parts and native SolidCraft files use assembly coordinates.

## Print and fit

1. Print base.stl and lid.stl as supplied, both already oriented for printing. Start with PLA, 0.4 mm nozzle, 0.2 mm layers, four walls, 25% infill and bridging enabled. Leave supports out of the spring slots. Check the 13.4 mm bridges across the release windows and remove any strings or first-layer flare before assembly.
2. Test the cover on the empty tray first. Align the USB cutouts and press straight down. Two 2 mm thick horizontal cantilevers flex in XY, with 0.8 mm nominal engagement and 0.4 mm skirt clearance per side. Press both catches inward through the bevelled windows just until clear, then lift vertically. Use blunt plastic picks if needed. Avoid forcing the arms or prying against the board. Inspect for whitening and cracking. Repeated cycling in PLA remains untested.
3. Drop four ordinary M3 hex nuts (5.5 mm flats, about 2.4 mm thick) into the 5.85 mm across-flats, 2.8 mm deep recesses. Check they seat below the post faces. Lower the board onto them and use four M3 × 6 mm pan head screws. No print pause is needed.
4. Fit the cover. Access BOOT and RESET through the two 4 mm holes with a blunt insulated probe. With USB at the top and the BNCs on the left, BOOT is on the left. The rectangular opening is for J5.
5. The four 6.9 mm holes span 100 × 50 mm on a 25 mm grid. Use M6 screws with flat washers. Select length for the 4 mm ear, washer and available tapped depth. Tighten lightly to avoid crushing the PLA.

## Checks and limitations

Both STL meshes were checked for a single closed volume. The two STEP parts were checked for static interference with one another and the 97 solids of the supplied photodiode-reader.step (PCB blob fbe168b6a7ef7121e919a0bcc82d358b661ce21a in KiCad). The supplied export omits the ESP32 module. A 20 × 19 × 5 mm keepout at its nominal centre was checked separately. No antenna cable provision.

The tests include 18 mm diameter BNC collars from Z = 14.2 mm through the 20.4 mm apertures, a 15 × 8 mm USB plug body, a 4 × 7 mm J5 plug, two 2 mm probes and M3 fasteners. Verify actual mating depth, cable grips, solder tails and printed tolerances. Static checks do not establish latch fatigue life or physical connector fit. Support the board when mating BNC cables.

## Rebuild

Run from this directory with Python 3, uv and trimesh installed. Run python build.py to generate the SolidCraft 0.68.0 command sequences, native parts, STEP and STL files. Adjust snap, collar and nut_flats in build.py to suit your print. Keep the two STL files separate for slicing.

With CadQuery also installed, run python check.py /path/to/photodiode-reader.step to test the parts and regenerate assembly.step. The assembly uses the supplied KiCad STEP at translation (-40.75, 40, 8) mm. It omits screws, nuts and dummy keepouts. The source board STEP and generated assembly are excluded from Git. The downloadable archive includes the generated assembly.
