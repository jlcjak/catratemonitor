# catratemonitor

Made with <a href="https://github.com/BackplaneWorks/Backplane"><img src="https://raw.githubusercontent.com/BackplaneWorks/Backplane/b25d653ed177773ffa354bd727b68f56671b9385/assets/icon/backplane-128.png" width="22" height="22" align="absmiddle" alt=""> <strong>Backplane</strong></a>

CatMon is a small round pod that measures a cat's heart rate while the cat sleeps. Rest it on the cat's belly or flank and it reads the pulse optically through the fur. The current BPM shows on an e-paper display on top and is sent to a phone over Bluetooth LE.

<p align="center">
  <img src="docs/images/catmon_front.jpg" width="48%" alt="CatMon, display side">
  <img src="docs/images/catmon_back.jpg" width="48%" alt="CatMon, sensor side">
</p>

## How it works

The sensor is a MAX86141 optical front end on the underside of the board. It drives two 940 nm infrared LEDs and one 660 nm red LED and reads two large photodiodes. Infrared and red get through thick, light-coloured fur much better than the green light most wrist trackers use. The optics sit behind cast clear-epoxy windows in an opaque black base, and a foam gasket blocks light from going straight from the LEDs to the photodiodes.

An ESP32-C3-MINI-1 module runs the device and handles BLE. It shares one SPI bus between the AFE and a Waveshare 1.54" e-paper module that plugs into an 8-pin JST SH connector. E-paper keeps the last reading visible at almost no power and doesn't light up a dark room.

Power comes from a small 1S LiPo, charged over USB-C by a TP4054. A slide switch turns the device on and off. The board is a 56 mm circle with four layers, and the case is a two-piece 3D print: a black base and a light-coloured lid that twists on with a bayonet.

**[How to make it](docs/assembly.md)**: the buying list, printing and step-by-step assembly, with renders of each step.

Full specifications, the circuit breakdown, pin maps and the display connector pinout are in [docs/hardware.md](docs/hardware.md).

## Repository

- `hardware/catmon/` holds the KiCad 10.99.0-bp.17.3 project: schematic, PCB, design rules and the project's own symbols and footprints. It includes the project-specific symbols and footprints. Standard KiCad libraries are also required. The reviewed PCB and assembly exports are in [`hardware/catmon/fabrication/`](hardware/catmon/fabrication/).
- `mech/` holds the enclosure as FreeCAD models and STEP files (base, lid, optical windows, gasket template), along with a STEP of the board and the full assembly. The case is parametric: change `catmon_params.py` and run `catmon_base.py` / `catmon_lid.py` in FreeCAD to regenerate the parts.
- `docs/` holds the assembly guide, the hardware reference, the parts list (`bom.csv`) and the renders.

## Status

The schematic is complete. The PCB layout is still in progress and doesn't pass DRC yet, so no fabrication files are included. Firmware and the phone app will come later.
