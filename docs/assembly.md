# How to make it

**Prototype revision notice.** The current PCB places J3 on the southeast side and SW1 at the east edge, y=0. The printed case and illustrated cable path require a switch-slot and cable-corridor refit before printing. Test the board with a current-limited battery simulator before attaching a real LiPo.

This guide covers building one CatMon from bought and printed parts: the parts to order, the printing, and the assembly, step by step.

![Exploded view of every part](assembly/01_exploded.jpg)

## What you need

### Parts to order

| # | Item | Qty | Notes |
|---|---|---|---|
| 1 | Main board, assembled | 1 | 56 mm round, 4 layers, 1.6 mm, parts on both sides. Order it assembled from the KiCad project in [`hardware/catmon`](../hardware/catmon). The full parts list with manufacturer part numbers is in [`bom.csv`](bom.csv). |
| 2 | Waveshare 1.54" e-Paper Module (G) | 1 | The module version, with the driver board and the 8-pin JST PH 2.0 header. Not the bare panel. |
| 3 | 1S LiPo cell, 3.7 V | 1 | Maximum 30 × 25 × 5.5 mm, with a protection circuit. A "502530" size cell (around 250–300 mAh) fits. The board charges at about 150 mA. |
| 4 | JST SH 1.0 mm 2-pin plug (SHR-02V-S) with pre-crimped leads | 1 | For the battery. Most small LiPo cells come with a JST PH 2.0 plug or bare wires, so you will need to change the plug. |
| 5 | JST SH 1.0 mm 8-pin plug (SHR-08V-S) with pre-crimped leads | 1 | Board end of the display cable. |
| 6 | JST PH 2.0 mm 8-pin plug (PHR-8) with pre-crimped leads | 1 | Display end of the display cable. The cable that comes with the Waveshare module has a PH plug at one end; you can cut it and use that half. |
| 7 | M2 × 6 countersunk screw (ISO 10642 / DIN 965) | 3 | Holds the board in the base. Stainless steel. |
| 8 | M2 hex nut (ISO 4032 / DIN 934) | 3 | |
| 9 | M2.5 × 4 pan-head thread-forming screw for plastic | 4 | Holds the display module in the lid. |

### Materials

| Item | Amount | Notes |
|---|---|---|
| Clear casting epoxy | A few ml | Low-viscosity, water-clear. It forms the three optical windows. |
| Smooth tape | Small strip | Packing tape or polyimide tape. It holds the epoxy while it cures. |
| Black closed-cell foam sheet, 0.5 mm | About 25 × 15 mm | Optical gasket. Black silicone sealant also works. |
| Thin double-sided tape, 0.3 mm max | About 25 × 20 mm | Holds the battery against the back of the display. Anything thicker won't fit. |
| Heat-shrink tubing, 1–2 mm | A few cm | Only needed if you splice the display cable. |

### Printed parts

| Part | File | Material |
|---|---|---|
| Base | [`mech/catmon_base.step`](../mech/catmon_base.step) | **Opaque black.** MJF PA12, or black PLA/PETG. It touches the skin and must block stray light. |
| Lid | [`mech/catmon_lid.step`](../mech/catmon_lid.step) | A light colour, such as ivory or apricot PLA, or white PA12. The charge LED shines through a thin spot in the lid. |

The gasket outline is in [`mech/catmon_gasket.step`](../mech/catmon_gasket.step). Use it as a cutting template.

### Tools

- Precision screwdrivers (cross, sizes 0 and 1)
- Small pliers or a 4 mm nut driver
- Craft knife and a cutting mat
- Tweezers
- Mixing cup, toothpick or syringe for the epoxy
- Multimeter (to check battery polarity)
- Optional: JST crimp tool, soldering iron

## 1. Print the case

![Base and lid, inside up](assembly/02_printed.jpg)

**FDM:** 0.16–0.20 mm layers, 0.4 mm nozzle, 4 perimeters.

- **Base:** print it skin side down, with removable supports around the raised sensor island.
- **Lid:** print it on its seam (open side down), with supports inside only. Keep supports off the display bezel and the outer surfaces.

**MJF:** order the base in black PA12. Ask for, or do, a thorough powder clean-out.

After printing, clean out the three optical openings, the screw holes, the USB-C and switch openings, and the bayonet tracks inside the base rim. The lid's bayonet lugs must slide freely in those tracks.

## 2. Cast the optical windows

The sensor looks through three windows in the base: one in the middle for the LEDs and one each side for the photodiodes. They are cast in place with clear epoxy.

**2a. Tape the outside.** Turn the base over. Stick smooth tape firmly over all three openings on the skin side. Press the edges down so no epoxy can leak out.

![Tape over the openings](assembly/03_tape.jpg)

**2b. Pour from the inside.** Turn the base back over and set it level. Mix the epoxy and let the bubbles rise for a few minutes. Fill each opening from the inside up to its ledge using a toothpick or syringe.

Don't overfill. The pocket above each ledge must stay empty, because the LEDs and photodiodes on the underside of the board sit in those pockets. Pop any bubbles with a pin.

![Fill each opening up to the ledge](assembly/04_pour.jpg)

**2c. Let it cure fully**, as long as the epoxy maker says. Then peel off the tape. The windows should be clear and flush with the rims around them. Trim any flash with a sharp blade.

![Finished windows from the skin side](assembly/05_windows.jpg)

## 3. Fit the gasket

The gasket stops LED light from reaching the photodiodes through the inside of the case. Without it the sensor reads its own LEDs instead of the cat.

Cut the gasket from 0.5 mm black foam using `catmon_gasket.step` as the template. It is a rectangle with two internal bars that run between the three windows. Lay it in the shallow recess around the windows. Its outer edge and both bars must sit closed all round.

If you use silicone instead, lay a thin, continuous bead along the same path and let it skin over before fitting the board.

![Gasket into the recess](assembly/06_gasket.jpg)

## 4. Install the board

**4a. Drop the board in**, components up. Tilt it so the USB-C connector goes into the side opening first, then lower the far side. The power switch lands in its scoop on the opposite side, and the three mounting holes line up with the holes in the base. The foam gasket compresses under the board.

![Board into the base](assembly/07_board.jpg)

**4b. Screw it down from the outside.** Hold the board in place and stand the base on its edge. Push an M2 × 6 countersunk screw through each of the three holes from the skin side. Thread an M2 nut onto each one from the board side, then tighten until the heads sit flush with the skin side. Don't overtighten: the foam only needs light, even pressure.

![Countersunk screws from the skin side](assembly/08_screws.jpg)

**4c. Check.** The USB-C port should sit centred in its opening and the power switch should slide freely through the scoop. These are the parts you will connect to next:

![Board installed](assembly/09_board_done.jpg)

| Ref | What | Used for |
|---|---|---|
| J1 | USB-C | Charging and programming |
| J2 | JST SH 2-pin | Battery |
| J3 | JST SH 8-pin | Display |
| SW1 | Slide switch | Power on/off |
| SW2 | Button | BOOT (bootloader) |

## 5. Mount the display in the lid

Put the lid upside down on a soft cloth. Place the display module in it with the glass facing down into the window. The 8-pin PH header goes on the side shown. Fix it with four M2.5 × 4 screws into the lid's posts. They cut their own thread, so drive them in slowly and stop as soon as they are snug.

![Display into the lid](assembly/10_display.jpg)

## 6. Fit the battery

Stick the thin double-sided tape onto the back of the display module, between its parts and clear of the PH header. Press the LiPo cell onto it.

![Battery onto the display back](assembly/11_battery.jpg)

## 7. Make the cables

**Battery lead.** Fit the cell with a JST SH 2-pin plug. On J2, **pin 1 is GND (−) and pin 2 is BAT+ (+)**. Battery leads use no standard colours or pin order, so check with a multimeter before plugging in. A reversed cell can damage the board.

**Display cable.** Make an 8-wire cable about 60–80 mm long, with a JST SH 8-pin plug at the board end and a JST PH 8-pin plug at the display end. Wire it straight through, pin 1 to pin 1. Both connectors use the same order:

| Pin | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Signal | VCC | GND | DIN | CLK | CS | DC | RST | BUSY |

Check the order against the labels printed on the Waveshare module, not against the wire colours. The fastest way is to buy pre-crimped SH and PH leads and splice them, or to cut the cable that comes with the module and splice its PH half onto an SH lead. Insulate each joint with heat-shrink.

## 8. Connect

Put the lid subassembly next to the base as shown. Plug the display cable into the display's PH header and into J3, then plug the battery into J2. Both JST SH plugs are keyed. Verify the battery harness polarity with a multimeter before connecting it, and connect the battery before USB. Push them straight in until they click, and don't pull on the wires to remove them.

![Display cable and battery connected](assembly/12_wiring.jpg)

**Test before closing.** Slide SW1 on. After firmware is loaded, allow 15–20 seconds for a display update and at least 180 seconds between refreshes. Plug in USB-C: the red charge LED lights while the battery charges.

To flash firmware, hold SW2 (BOOT) while you plug in USB or switch on. The ESP32-C3 then starts in its USB bootloader. With the case closed, you can reach SW2 through the small hole in the lid with a pin.

## 9. Close the case

Fold the cables into the space beside the battery, with no wire across the edge of the base. Hold the lid over the base turned about 12° anticlockwise from its closed position, so the bayonet lugs line up with the entry slots. Lower it straight down, then turn it clockwise until it stops and locks.

![Lower the lid and twist to lock](assembly/13_close.jpg)

To open it, turn the lid anticlockwise and lift.

## Done

![Finished pod, display side](images/catmon_front.jpg)
![Finished pod, sensor side](images/catmon_back.jpg)

Rest the pod, windows down, on the cat's belly or flank while it sleeps. Fur with good skin contact under the windows gives the best signal.
