# Photodiode reader · Rev B

[View the A3 schematic](Reader.pdf) · [Order list](BOM.csv) · [Editable project](Reader.kicad_pro)

This prototype samples two or three SM1PD1B heads simultaneously during a motorized attenuator sweep. The intended source is a fiber-coupled diode at 520 or 1064 nm below 100 mW. The optical system is expected to reach at most about 1000:1 extinction. The first PCB layout is routed. Firmware and bench qualification remain open.

Open Reader.kicad_pro in KiCad 10 with the standard footprint and 3D packages installed. Keep Reader.kicad_sym and sym-lib-table beside the schematic. Rev B replaces the multiplexed ADC, changes the module footprint and adds a negative supply. A Rev A PCB cannot accept these changes as substitutions.

| BNC | Optical path | ADS131M03 input | Two-channel assembly |
| --- | --- | --- | --- |
| J1 | Dump | AIN0P, pin 3 | Fit |
| J2 | Transmission | AIN1P, pin 6 | Fit |
| J3 | After second Brewster window | AIN2P, pin 7 | Omit J3, U3, R5, R6, C7, C8, C9 and C30 |

The BOM covers 55 or 63 board components plus the external heads. Use a BNC cable per head without a 50 Ω termination. Ground each shell (anode). Each centre conductor (cathode) connects to a virtual ground. The three ADC negative inputs return to local analog ground. Disable channel 2 in the two-head build and respect the ADC frame format.

## Four-layer PCB draft

[Open the board](Reader.kicad_pcb) · [Dimensioned top view](Layout.png)

![Top copper and BNC plug clearance](Layout.png)

The 70 × 70 mm board has top-side placement throughout, including vertical through-hole BNC jacks and J5. USB-C faces the top edge in the drawing. Coordinates below are in millimetres from the upper left, with Y increasing downward.

| Feature | X | Y |
| --- | --- | --- |
| J1, J2, J3 centre contacts | 8.35 | 9.25, 34.25, 59.25 |
| Left M3 holes, Ø3.2 | 15.6 | 21.25, 46.25 |
| Right M3 holes, Ø3.2 | 62.5 | 6, 56 |
| USB-C centreline at edge | 50.75 | 0 |

J1–J3 use [HenryTech HL-BNC-KHDA, C19712152](https://jlcpcb.com/partdetail/HenryTech-HL_BNCKHDA/C19712152). Keep the project fp-lib-table, Reader_BNC.pretty and HL-BNC-KHDA.step together. The [drawing](https://atta.szlcsc.com/upload/public/pdf/source/20231222/C8B4E4D99B23C3A18123A3A5B62ADAF4.pdf) specifies a 12 mm square base, 10 mm square post pattern and 1.1 mm pins. The footprint uses five Ø1.30 mm finished holes and Ø2.30 mm pads. KiCad pad 1 is the centre contact, and all four shell posts share pad 2. The STEP is a simplified clearance model (14.5 mm above board, 3.5 mm tails). This jack has no bulkhead nut. Support the PCB against mating loads and check enclosure clearance. It requires the updated board drilling.

At 25 mm pitch, two 16 mm collars leave 9 mm between them. The dashed circles are planning envelopes. Check the actual plug grips, bayonet rotation, panel thickness and wrench access before making an enclosure. The inner mounting holes are set back to clear the BNC hardware.

| Layer | Use |
| --- | --- |
| F.Cu | All components, detector and feedback paths, USB and most signals |
| In1.Cu | Continuous ground reference |
| In2.Cu | Analog 3.3 V on the left and digital 3.3 V on the right |
| B.Cu | Ground pour, negative supply, selected SPI and power routes |

Both variants use the same copper. Check the two-head population omissions in the table above. KiCad 10.0.8 found zero DRC violations, unconnected items or schematic parity issues after zone refill. Repeat with `kicad-cli pcb drc --refill-zones --schematic-parity --exit-code-violations Reader.kicad_pcb`.


**Before fabrication** confirm the fabricator's 1.6 mm stackup and impedance. The main USB pair is 0.18 mm wide with 0.20 mm edge gap over In1, with local fanout at the pads. Adjust for 90 Ω differential on the selected stackup. Review the oscillator land difference below, module thermal pad drilling (0.20 mm), tenting and assembly process. Ordinary routing vias are 0.55/0.25 mm. Validate the actual mating parts, TIA stability, dark noise and switching pickup on hardware.

## Analog range

U8 generates approximately −230 mV for the three amplifier negative supplies. Their noninverting inputs are grounded. The extra supply headroom allows a signed dark reading near zero without deliberately reverse-biasing the detectors. Capture dark offsets after warm-up and check for drift throughout a sweep.

- R1, R3 and R5 are 10 kΩ, 0.1%, 10 ppm/°C thin film. At 100 µA expect 1 V. The ideal converter limit at gain 1 is 120 µA with the internal 1.2 V reference. Flag readings beyond 100 µA. At 1000:1 with 1 V maximum, the minimum signal is 1 mV. Measure repeatability at that level.
- The 10 nF C0G feedback capacitor gives a nominal 100 µs time constant and 1.59 kHz pole. The 100 Ω and 10 nF ADC input network adds about 1 µs. Calibrate channel gains in circuit to include ADC input loading. Match the feedback capacitors if differential timing matters.
- Attenuate each branch independently for its maximum possible power. Do not direct the full source into a head. OD 3 at the actual wavelength gives 100 µW from 100 mW. An illustrative 0.65 A/W would give 65 µA. For measured responsivity S in A/W and branch power P in watts, require total transmission T ≤ 0.0001/(S × P). Verify power, beam area and linearity before sweeping. Check for polarization sensitivity in the sampling optics.
- Calibrate each assembled optical path separately at each wavelength. Monitor detector temperature, particularly at 1064 nm. For PWM drive, verify peak linearity and assess modulation aliasing.

## Sweep timing

| Signal | ESP32-S3 GPIO | Connection |
| --- | --- | --- |
| CS / SCLK / DIN / DOUT | 21 / 13 / 11 / 12 | SPI from MCU perspective uses MOSI on 11 and MISO on 12 |
| DRDY | 14 | Timestamp the ADC ready edge |
| SYNC/RESET | 45 | Active low, normally high |
| Position marker | 4 | J5 pin 1, common ground on pin 2 |
| USB D− / D+ | 19 / 20 | Native USB |

J5 is an optional 2.54 mm female socket for a short, shared-ground 3.3 V push-pull timing signal. The input has 1 kΩ series resistance and a 10 kΩ pull-down. It has no isolation, level translation or external surge protection. Do not connect 5 V or industrial signals directly. Leave J5 open if unused.

1. Use the 8.192 MHz oscillator, high-resolution mode with 4.096 MHz modulator clock, gain 1, global chop off and equal channel phase settings. OSR 512 gives 8000 frames/s. OSR 1024 gives 4000 frames/s. Confirm the measured DRDY period. Discard startup and filter transients. For five 24-bit words per frame at 8 kHz the wire payload is 960 kbit/s. Start with 4 MHz SPI, mode 1, and verify frame integrity and missed deadlines.
2. Timestamp DRDY and J5 rising edges against the same hardware timer. Pair each marker with the controller's recorded encoder angle by sequence number. Use repeated markers during acceleration and interpolate unwrapped measured angles. One start pulse alone cannot capture velocity ripple. Reject missing markers, lost frames and turnarounds. Use internal memory for DMA and PSRAM for queued frames. USB packet arrival time is unsuitable for angle assignment.
3. Estimate the effective optical timestamp as DRDY time minus total delay. The ideal steady-state sinc³ group delay is 3(OSR − 1)/(2 fmod). At 8 kHz this contributes 187 µs. Including both analog poles gives about 288 µs at low frequencies, or 0.026° at 90°/s. At 4 kHz the estimate is 476 µs. These are starting estimates. Include encoder latency, output pipeline, timestamp skew and any software filters in measurements.
4. Sweep both ways at several known speeds. Compare crossing angles on a steep slope against stopped readings. For equal and opposite speeds, divide the signed forward/reverse separation by twice the speed to estimate delay if backlash is negligible. Separate speed-dependent lag from hysteresis. Validate at held-out angles and slow down if the curve is smeared. A time shift cannot restore lost bandwidth.
5. Subtract dark codes and multiply each channel by its calibrated watts-per-code coefficient. Log the simultaneous sum and Ptrans/(Ptrans + Pdump). This ratio describes the collected split. Absolute transmission requires an incident reference or calibrated loss model. Never add the downstream third reading to the sum. Evaluate Pafter/Ptrans only above the denominator noise floor. Bin by corrected angle before averaging.

## Bring-up and layout

- Check +3.3 V analog, +3.3 V digital and VNEG under load. U6 feeds AVDD, the TIAs and U8. U7 feeds DVDD, Y1 and the ESP32-S3-WROOM-1U-N8R2 (8 MB flash, 2 MB PSRAM). Leave the external antenna connector unused with radios disabled. SW1 resets the module. Hold SW2 during reset for ROM download. Verify USB inrush, current budget and rail sequencing.
- Keep the LM7705 flying and reservoir capacitor loops short and remote from summing nodes. Check effective capacitance under bias and measure charge-pump spurs with dark inputs. Keep an uninterrupted ground plane and separate noisy return paths from the BNC inputs. Evaluate table, USB and motor ground loops. There is no galvanic isolation or detector surge clamp.
- Place D1 at J4, R11/R12 at U5 and R15 at Y1. Check 90 Ω USB differential routing. Keep CLKIN short. Use local ADC bypassing including 220 nF at CAP. Check amplifier stability with the actual cables and detectors. Test with calibrated current sinks at 0, 0.1, 1, 10 and 100 µA.
- J1–J3 use the local STEP. Other footprints reference standard KiCad models. Y1 uses the SG8002LB 5032 package model as a mechanical proxy for FD0810004. Its pad centres match 2.54 × 2.2 mm. KiCad pads are 1.6 × 1.5 mm versus the FD drawing's 1.7 × 1.5 mm nominal lands. Review before layout. Confirm BNC clearance, socket orientation, stock and assembly availability before ordering.

KiCad 10.0.8 ERC reports two errors and three warnings, unchanged by the connector swap. Run `kicad-cli sch erc --exit-code-violations Reader.kicad_sch` and `python3 verify.py` after edits. These check connectivity, pad numbering, model references and BOM consistency. They do not establish mechanical fit or measurement accuracy.

## References

[Thorlabs SM1PD1B](https://www.thorlabs.com/item/SM1PD1B) · [TI OPA333](https://www.ti.com/product/OPA333) · [ADS131M03](https://www.ti.com/lit/ds/symlink/ads131m03.pdf) · [LM7705](https://www.ti.com/lit/ds/symlink/lm7705.pdf) · [FD oscillator](https://www.diodes.com/datasheet/download/FD_3-3V.pdf) · [Espressif hardware guidelines](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/index.html)
