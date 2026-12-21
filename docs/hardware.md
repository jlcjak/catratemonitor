# CatMon hardware reference

## Specifications

| | |
|---|---|
| MCU / radio | ESP32-C3-MINI-1-H4X (RISC-V, BLE 5) |
| AFE | MAX86141, SPI, 2 photodiode inputs |
| Emitters | 2 × VSMY12940 (940 nm IR), 1 × 660 nm red (PLCC-2835) |
| Detectors | 2 × VBPW34S |
| Display | Waveshare 1.54" e-Paper Module (G), SPI, external on J3 |
| Battery | 1S LiPo, max 30 × 25 × 5.5 mm, J2 |
| Charging | USB-C, TP4054, I<sub>CHG</sub> ≈ 147 mA (R<sub>PROG</sub> = 6.8 kΩ) |
| Rails | 3.3 V (RT9080-33), 1.8 V AFE (LP5907-1.8) |
| PCB | Ø56 mm, 4 layers, 1.6 mm, parts on both sides (optics on bottom) |
| Enclosure | Ø61 mm base / Ø67.5 mm lid, 2-piece printed, bayonet closure |

## Circuit

| Ref | Part | Function |
|---|---|---|
| J1 | HRO TYPE-C-31-M-12 | USB-C (power + ESP32-C3 native USB) |
| U1 | USBLC6-2SC6 | USB D+/D− ESD |
| D9 | SMF5.0A | VBUS TVS |
| U2 | TP4054 | Li-ion linear charger |
| Q1–Q4 | AO3401A | USB/battery power path, switched supply and charger-safe reverse-battery protection (Q2/Q4, R19/R21) |
| SW1 | Alps SSSS811101 | Power slide switch (drives P-FET gate) |
| U3 | RT9080-33 | 3.3 V LDO (MCU, display) |
| U4 | LP5907-1.8 | 1.8 V LDO (AFE) |
| U5 | ESP32-C3-MINI-1-H4X | MCU, BLE |
| U6 | MAX86141 (WLP-20) | Optical AFE |
| U7 | SN74LVC1T45 | 1.8 V → 3.3 V level shift on AFE SDO |
| D4, D6 / D5 | VSMY12940 / 660 nm | LED1, LED3 / LED2 drivers |
| D7, D8 | VBPW34S | PD1, PD2 |
| D1 / D3 | Red / green 0603 | Charge / status LEDs |
| SW2 | XUNPU TS-1088 | BOOT |
| J2 | JST SM02B-SRSS-TB | Battery |
| J3 | JST SM08B-SRSS-TB | Display |

Battery voltage is measured on IO3 through a 1 MΩ / 1 MΩ divider.

### ESP32-C3 pin map

| GPIO | Net | | GPIO | Net |
|---|---|---|---|---|
| IO0 | EPD_BUSY | | IO7 | SPI_MOSI |
| IO1 | EPD_RST | | IO8 | LED_STATUS |
| IO2 | MAX_CS | | IO9 | BOOT |
| IO3 | VBAT_SENSE (ADC) | | IO10 | SPI_MISO |
| IO4 | EPD_DC | | IO18 / IO19 | USB D− / D+ |
| IO5 | EPD_CS | | IO20 / IO21 | UART RX / TX (test pads) |
| IO6 | SPI_SCLK | | | |

The AFE and the display share SCLK/MOSI, and each has its own CS.

### J3 — display connector (JST SH 8-pin, 1.0 mm)

| Pin | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Signal | 3V3 | GND | DIN | CLK | CS | DC | RST | BUSY |

The Waveshare module uses a JST PH 8-pin header. Use an SH-to-PH harness and match the wires by signal name.

## Enclosure and assembly

See [assembly.md](assembly.md) for the buying list, printing and step-by-step assembly.

## Prototype verification

The December 2026 board revision passes KiCad ERC and DRC (zero errors, warnings, unconnected pads or schematic parity findings). The fabrication archive has exact Gerber connectivity across 64 nets and the assembly files contain 65 placements (60 top, 5 bottom).

- Use a protected 1S 4.2 V LiPo with polarity verified at J2. Attach the pack before USB, and cycle USB if a deeply depleted pack fails to connect. Bench-test charging, reverse polarity and cutoff with a current-limited battery simulator first.
- Begin with IR current approximately 54 mA per LED pending repetitive-pulse qualification and enforce the loaded-cell cutoff at 3.5 V. Poll the optical FIFO at least every 50 ms. Refresh the e-paper screen no more often than every 180 s.
- Verify USB enumeration in both connector orientations and EMI performance on the prototype. The full-speed data traces are continuous, but differential impedance has not been validated.
- J3 is east-facing at (+18.5, −9.5) mm relative to board centre; SW1 is at y=0. Existing enclosure CAD and illustrations require a cable corridor and switch slot refit before printing.
