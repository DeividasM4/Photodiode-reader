# Photodiode reader

[View the A3 schematic](Reader.pdf) · [Order list](BOM.csv) · [Editable project](Reader.kicad_pro)

Revision A is a schematic prototype for a motorized attenuator with a fiber-coupled 520 nm or 1064 nm diode source below 100 mW. It measures average photocurrent at settled positions. PCB layout, firmware and bench qualification remain open.

Open Reader.kicad_pro in KiCad 10 with the standard footprints and 3D packages installed. Keep Reader.kicad_sym and sym-lib-table beside the schematic. All 52 placements use standard footprints with STEP references. No custom mechanical library is required. The SM1PD1B heads are external. Use one BNC cable per head, with no 50 Ω termination. Verify connector access and BNC spacing in the enclosure before routing.

| Input | Optical path | ADC selection | Two-channel build |
| --- | --- | --- | --- |
| J1 | Dump | CH0 − CH3 | Fit |
| J2 | Transmission | CH1 − CH3 | Fit |
| J3 | After second Brewster window | CH2 − CH3 | Omit J3, U3, R5, R6, C7, C8, C9 and skip CH2 |

The BOM includes both assembly quantities. The order links identify catalog parts. Confirm stock, price and manufacturer before ordering. The feedback capacitor and ADC reservoir share one 0805 C0G part. Use the specified TI OPA333 pinout. The originally proposed MCP6006U has a different pin assignment. U4 uses the TSSOP-20 /ST variant for easier assembly.

## Operating range

The grounded anode goes to the BNC shell. The centre conductor carries the cathode at about 160 mV reverse bias. This pedestal provides output swing for dark measurements without a negative supply. R15 and R16 derive it from the analog rail. C22 filters it. Measuring against CH3 removes much of the common pedestal but leaves detector leakage, amplifier error and ADC loading to calibrate.

- Each 10 kΩ feedback resistor produces 10 mV/µA. At 200 µA expect 2.16 V absolute and 2.00 V differential. The nominal ADC limit is 240 µA at gain 1 with the internal 2.4 V reference. Reserve headroom and flag readings over 200 µA.
- The 10 nF feedback capacitor gives a nominal 100 µs time constant and 1.59 kHz pole. The 100 Ω and 10 nF network at each ADC input isolates sampling transients. Verify settling and gain with actual cable lengths, ADC clock and source impedances. The switched ADC input can introduce a gain error.
- **Attenuate each path independently** for the maximum power that could reach that port during a sweep. Do not send 100 mW directly to a detector. A starting OD 3 at the actual wavelength gives 100 µW at 100 mW input. Even at an illustrative 0.65 A/W this is 65 µA. Confirm actual transmission, beam area, detector linearity and optical component ratings. Use a power meter before connecting the heads.
- For responsivity S in A/W and worst-case branch power P in W, require total transmission T ≤ 0.0002/(S × P). Include the pickoff, filters and other losses. Measure S × T for each assembled path separately at each wavelength. Avoid polarization-dependent sampling unless characterized over the full sweep.
- At a 2 V span, 10⁻⁵ transmission gives only 20 µV. Determine the floor from dark drift and repeatability before claiming extinction. A higher gain range may be needed. Silicon response near 1064 nm warrants particular attention to head temperature. For pulsed or PWM operation check peak linearity separately and average over whole cycles.

## Bring-up

1. Inspect the rails and current with a current-limited USB source. U6 feeds the amplifiers and both U4 supplies so DVDD tracks AVDD. U7 supplies the ESP32-S3. Check startup, USB inrush, host current budget and regulator temperature. Disable both radios. SW1 resets the module. Hold SW2 while resetting for ROM download.
2. With the inputs dark, check the pedestal, then test with a calibrated current sink from BNC centre to ground. Check 0, 10, 100 and 200 µA. Scope each amplifier for overshoot and oscillation with the intended head and cable attached. Verify recovery from overload.
3. Use SPI with CS GPIO10, SCK GPIO12, MOSI GPIO11, MISO GPIO13 and IRQ GPIO9. USB D− and D+ use GPIO19 and GPIO20 respectively. Enable U4's internal oscillator and internal reference explicitly. Allow reference startup and thermal settling. Start at gain 1. Select the input pairs manually through MUX and restart conversions after changes. Wait for a fully settled result via IRQ. Check timing against the chosen oversampling ratio.
4. After motor settling, alternate dump and transmission readings. Bracket transmission with dump readings and interpolate the dump to the transmission timestamp. Reject unstable intervals. The ADC is multiplexed. For fast correlated fluctuations, quantify ratio error against a simultaneous instrument.
5. Record shuttered offsets and derive a watts-per-code coefficient per path using a reference meter. For each channel compute P = (code − dark) × coefficient. Log both Ptrans/(Ptrans + Pdump) and the sum. The ratio describes the split of collected power. Absolute transmission requires an incident-power reference or a calibrated loss model. Never add the downstream third reading to that sum. Use Pafter/Ptrans for second-window throughput when the denominator is above the noise floor.

## Layout and checks

Keep each inverting node short and clean, with feedback parts at the pins. Keep USB, SPI and antenna currents away from the inputs. Use an uninterrupted return plane, local bypassing and the module antenna keepout. Place D1 by J4 and the USB resistors by U5. Check the BNC shell to optical table and host return paths. There is no galvanic isolation or detector input surge clamp. Evaluate insulated mounts and a full-speed USB isolator if needed.

KiCad 10.0.8 ERC passed with zero errors and warnings. Run `kicad-cli sch erc --exit-code-violations Reader.kicad_sch` and `python3 verify.py` after edits. These check connectivity and library mapping, not analog performance or mechanical fit.

## References

[Thorlabs SM1PD1B](https://www.thorlabs.com/item/SM1PD1B) · [Detector specification, archived](https://wp.optics.arizona.edu/milster/wp-content/uploads/sites/48/2016/06/Silicon-Detector-SM1PD1B-SpecSheet.pdf) · [TI OPA333](https://www.ti.com/product/OPA333) · [Microchip MCP3562R](https://www.microchip.com/en-us/product/MCP3562R) · [Espressif hardware guidelines](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/index.html) · [TI TPS7A20](https://www.ti.com/product/TPS7A20)
