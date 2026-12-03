# CatMon — a heart-rate pod for a sleeping cat

<p align="center">
  <img src="docs/images/catmon_front.jpg" width="48%" alt="CatMon pod, display side">
  <img src="docs/images/catmon_back.jpg" width="48%" alt="CatMon pod, sensor side">
</p>

## The story

It started on the sofa. My cat was asleep on his back, belly up and paws folded,
and every so often his whole body rose and fell with a slow breath. I wondered
how fast his heart was beating right then. Nothing I owned could tell me. Vet
stethoscopes need a cat who sits still while awake, and wearable trackers are
made for wrists, not for thick white fur.

So I set out to build something small enough to rest on him while he sleeps.

**CatMon** is a round, soft-edged pod about the size of a cookie. You set it
gently on a sleeping cat. Its dark underside looks through the fur with
infrared and red light. The small e-paper screen on top shows the beats per
minute, and the number is also sent to your phone over Bluetooth. There are no
straps, wires or clips. If the cat wakes up and walks off, the pod just rolls
onto the cushion.

Some choices that shaped it:

- **Light that gets through fur.** Many fitness trackers use green light, but
  green barely gets through a dense, pale coat. CatMon uses two 940 nm infrared
  LEDs and one 660 nm red LED. A MAX86141 optical front end reads them through
  two large photodiodes.
- **A screen that doesn't glow.** E-paper shows the reading without lighting up
  a dark room or waking anyone. It also keeps the last value at almost no power.
- **Friendly on the outside.** The top shell is a warm, rounded lid with two
  small ears, so it looks like it belongs on a cat. The skin-side base is matte
  black, so stray light can't leak into the sensor. The optics sit behind clear
  windows instead of open holes, so fur and dust stay out.
- **A normal little gadget.** It runs from a small LiPo cell, charges over
  USB-C and has a real on/off switch.

## What's inside

| Block | Part |
|---|---|
| Brain + Bluetooth LE | ESP32-C3-MINI-1 module |
| Optical heart-rate front end | MAX86141 (WLP-20) |
| Emitters | 2 × Vishay VSMY12940 (940 nm IR), 1 × 660 nm red PLCC-2835 |
| Detectors | 2 × Vishay VBPW34S photodiodes |
| Display | Waveshare 1.54" e-Paper Module (G), on an 8-pin JST SH connector |
| Battery | 1S LiPo (up to 30 × 25 × 5.5 mm) on a 2-pin JST SH connector |
| Charging | TP4054 linear charger, USB-C with USBLC6 ESD protection |
| Power | RT9080 3.3 V LDO, LP5907 1.8 V LDO for the sensor, P-MOSFET power switch |

The PCB is a 56 mm circle with four layers. USB-C sits on its edge, and the
optics are on the underside, facing the cat.

## Repository layout

```
hardware/catmon/   KiCad 10 project: schematic, PCB, custom symbols and footprints
mech/              Printed case (FreeCAD): base, lid, optical windows, gasket template,
                   plus STEP files of each part, the board and the full assembly
docs/images/       Renders
```

### Opening the design

- **Electronics:** open `hardware/catmon/catmon.kicad_pro` in KiCad 10 or newer.
  The project's own symbols and footprints come with it, so no external
  libraries are needed.
- **Case:** the `.step` files open in any CAD tool. Each printed part also has
  a parametric FreeCAD script. Change the dimensions in `mech/catmon_params.py`
  (for example, `EARS = False` for a plain round pod), then rebuild:

  ```bash
  cd mech
  for part in base lid; do QT_QPA_PLATFORM=offscreen freecad "catmon_${part}.py"; done
  ```

## Building one

1. **Print** the base in opaque black (MJF PA12 or PLA) and the lid in a light,
   warm colour such as apricot or ivory. A light lid lets the charge LED glow
   through the small chin dot.
2. **Cast the windows.** Tape over the outside of the three optical openings in
   the base. Fill them with clear casting epoxy from the inside, let it cure
   and peel off the tape.
3. **Seal the optics.** Cut a 0.5 mm black closed-cell foam gasket using the
   gasket template, and lay it in the recess around the windows. It stops light
   from going straight from the LEDs to the photodiodes.
4. **Fit the board** into the base with 3 × M2 × 6 countersunk screws and nuts.
5. **Fit the display** to the lid with 4 × M2.5 × 4 screws. Wire it to the board
   with a short 8-wire harness, JST PH at the display end and JST SH at the board
   end. Match the signals by name, not by position.
6. **Add the battery** under the display with thin foam tape, and plug it into
   the 2-pin connector. Check the polarity first.
7. **Close it up.** Set the lid about 12° anticlockwise from closed, press it
   down and twist it clockwise until the bayonet locks.

## Status

This is a work-in-progress personal project. The schematic is complete, and the
PCB layout and case are still being finished, so no prototype has been built
yet. Firmware and the phone app will come later. If you build one, be gentle:
CatMon is a curiosity for cat owners, not a veterinary instrument.
