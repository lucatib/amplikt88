# Output transformer specification

One transformer per channel (TR2 on `amplikt88.kicad_sch`), two matched ones for stereo. It couples a push-pull pair of KT88 in ultralinear class AB, 450 V B+, fixed bias, to an 8 ohm speaker, inside a feedback loop of about 17.4 dB.

The figures marked *model* come from `python3 spice/ot_study.py`, which reruns the simulation of the schematic with other transformers. Nothing here has been measured on hardware.

## Order sheet

| | Requirement | Notes |
|---|---|---|
| Type | Push-pull, ultralinear, with centre tap | |
| Primary impedance | 4 kohm anode to anode, +/-5 % | With 8 ohm on the secondary |
| Screen taps | 40 % of the turns of each half, counted from the centre tap | 40 to 43 % is acceptable |
| Secondary | 8 ohm | 4 and 16 ohm taps welcome, not required |
| Turns ratio | 22.4 : 1, whole primary to 8 ohm | 31.6 : 1 to 4 ohm, 15.8 : 1 to 16 ohm |
| Power | 70 W continuous sine at 30 Hz | 529 V rms across the primary, 23.7 V rms on 8 ohm |
| Power at 20 Hz | 30 W or more | Same flux as 70 W at 30 Hz |
| Primary inductance | 30 H or more, 30 to 80 H preferred | Whole primary, 50 Hz, 10 V rms, no DC. Above 100 H the coupling capacitors change, see "Other transformers" |
| DC unbalance | 6 mA between the halves with 25 H or more left | 10 % of the idle current |
| Leakage inductance | 15 mH or less, target 8 mH | Whole primary, secondary shorted, 1 kHz |
| Shunt capacitance | 1 nF or less, target 500 pF | Referred across the whole primary |
| First resonance | Above 40 kHz, target 60 kHz | |
| Frequency response | 20 Hz to 30 kHz within 1 dB at 1 W | Driven from 4.5 kohm anode to anode, 8 ohm load |
| Primary resistance | 60 ohm or less per half, halves within 10 % | |
| Secondary resistance | 0.35 ohm or less (8 ohm winding) | |
| Insertion loss | 0.4 dB or less | |
| Primary current, each half | 60 mA DC idle, 150 mA average and 0.2 A rms at full power, 0.4 A peak | The screen current flows in the part between tap and centre tap |
| Secondary current | 3 A rms continuous | 4.2 A if a 4 ohm tap is fitted |
| Working voltage | 450 V DC on the whole primary (470 V with the valves cold, over 500 V with high mains), plus the signal | Each anode swings from about 30 V to 850 V; 820 V peak between the anodes |
| Test voltage | 3 kV rms, 50 Hz, 1 minute, primary to secondary and core | Secondary to core 500 V. One secondary end is grounded in the amplifier |
| Insulation between halves | For 2 kV peak | An open or reactive load under overdrive raises the swing well above 850 V |
| Temperature | Class B (130 C) or better, 50 C ambient | It sits on the chassis next to four valves |
| Mounting | On the chassis, off the board, leads 300 mm or tags | Core at right angles to the mains transformer and the choke |
| Marking | Every lead identified, start of each winding marked | See the table below |
| Pair matching | Ratio within 1 %, inductance and leakage within 15 % | For the two channels |

Winding: the two halves of the primary symmetrical (same sections, same position relative to the secondary), primary and secondary interleaved in several sections. The screen-tap part of each half is wound within the same sections as the rest of that half, so the 40 % holds at high frequency too. Bifilar halves are not wanted: there are 820 V peak between them.

## Connections

Pin numbers are those of the symbol `amplikt88:OT_PP_UL`.

| Pin | Net | Goes to | Polarity |
|---|---|---|---|
| 1 | `OT_A1` | V3 anode (pin 3) | Start of the primary (dot) |
| 2 | `OT_UL1` | V3 screen through R17 | |
| 3 | `B_PLUS` | Centre tap, B+ | |
| 4 | `OT_UL2` | V4 screen through R18 | |
| 5 | `OT_A2` | V4 anode (pin 3) | End of the primary |
| 6 | `OT_S_HI` | Speaker +, feedback through R9 and C6 | Start of the secondary (dot) |
| 7 | `GND` | Speaker -, ground | |

Pin 6 must be in phase with pin 1: with the dots as drawn the feedback is negative. If the amplifier gains about 17 dB or oscillates when the feedback is connected, the secondary (or the two anode leads) is reversed.

## Where the numbers come from

**Primary impedance and power.** The Genalex data sheet gives, for a pair in ultralinear with 40 % taps and fixed bias at 460 V: 4 kohm anode to anode, 2 x 50 mA idle, 2 x 140 mA at full signal, 70 W at 2 % distortion. This amplifier runs at 450 V and 60 mA, so 4 kohm and 70 W. The same sheet gives 100 W into 4.5 kohm at 560 V, which this supply does not reach.

*Model*, schematic as drawn, 1 kHz into 8 ohm, at the drive where distortion reaches 1 %:

| Primary (ohm) | Turns ratio to 8 ohm | Power at 1 % THD (W) | THD at 37 W (%) | Anode swing (V) | Peak between anodes (V) | Peak cathode current (mA) | Average B+ current (mA) |
|---|---|---|---|---|---|---|---|
| 3300 | 20.3 | 64 | 0.09 | 95 to 779 | 687 | 397 | 286 |
| **4000** | **22.4** | **61** | **0.10** | **74 to 802** | **731** | **352** | **260** |
| 5000 | 25.0 | 54 | 0.17 | 57 to 823 | 769 | 300 | 230 |
| 6600 | 28.7 | 44 | 0.54 | 47 to 836 | 792 | 239 | 197 |

The KT88 model is fitted to the data sheet curves and gives 60 W at 1 % (75 W at 5 %), in line with the data sheet's 70 W at 2 %; the transformer is specified for 70 W. At 3.3 kohm the model gives more power, but the supply would have to deliver 285 mA on average (the mains transformer is rated 300 mA) and the valves work beyond the data sheet's conditions; above 5 kohm power is lost for little gain in distortion.

**Voltages.** At full power each anode swings about 400 V either side of B+, so it reaches 850 V to ground and the two anodes are 820 V apart. If the speaker is disconnected, or is strongly reactive, while the amplifier is overdriven, the load line no longer limits the swing: that is what breaks output transformers, hence the test voltage.

**Leakage inductance and capacitance.** The loop is rolled off inside the amplifier (C15 and R26 across the anodes of the driver pair when these tables were made; now the lag R29 15k + C17 180 pF at V1's anode), so that the margin depends little on the transformer; with the 17.4 dB of loop gain it crosses unity near 65 kHz. Leakage and capacitance then decide how much phase margin is left there. *Model*, feedback 180 k / 12 pF, C15 330 pF, R26 10k:

| Leakage (mH) | Capacitance | Unity loop gain (kHz) | Phase margin (deg) | Gain margin (dB) |
|---|---|---|---|---|
| 5 | 300 pF | 121 | 115 | 18 |
| 10 | 300 pF | 104 | 104 | 20 |
| 24 | 300 pF | 65.4 | 95 | 23 |
| 40 | 300 pF | 50.0 | 86 | 26 |
| 60 | 300 pF | 39.7 | 79 | 28 |
| 10 | 1 nF | 54.0 | 90 | 25 |
| 24 | 1 nF | 48.1 | 68 | 27 |
| 24 | 2 nF | 36.8 | 55 | 30 |
| 40 | 2 nF | 32.8 | 42 | 30 |

10 kHz square wave, overshoot in %:

| Leakage (mH) | Capacitance | 8 ohm | 8 ohm + 0.1 uF | 8 ohm + 1 uF |
|---|---|---|---|---|
| 5 | 300 pF | 1.3 | 1.3 | 0.8 |
| 10 | 1 nF | 1.1 | 1.1 | 3.1 |
| 24 | 300 pF | 1.2 | 1.2 | 3.3 |
| 40 | 2 nF | 6.8 | 8.0 | 26 |

Inside the limits of the order sheet (15 mH, 1 nF) the phase margin stays above 90 degrees, the gain margin above 17 dB, and the square wave overshoots 3.5 % or less with any load. The schematic is simulated with 24 mH and 300 pF, a mediocre transformer; with 40 mH and 2 nF it only misbehaves with 1 uF across the speaker. The transformer also sets the response without feedback at the top, so the resonance above 40 kHz is still worth asking for.

**Primary inductance.** With 40 H the output stage rolls off at about 8 Hz before feedback (the valves present about 4.5 kohm anode to anode, in parallel with the 4 kohm load). Inside the loop this pole meets the coupling networks C7, C8 / R11, R12 and the high-pass of the pair's second grid (R10, C16), so more inductance is not automatically better. *Model*:

| Primary inductance (H) | Unity loop gain (Hz) | Phase margin (deg) | Gain margin (dB) |
|---|---|---|---|
| 20 | 2.4 | 90 | 39 |
| 40 | 1.2 | 82 | 33 |
| 80 | 0.65 | 71 | 27 |
| 150 | 0.40 | 58 | 22 |
| 300 | 0.25 | 44 | 17 |

Inductance also changes with level, by a factor of three or more between a few volts and full power, which is why the range matters more than the single figure.

**Power at low frequency.** The core is sized by the voltage it must take at the lowest full-power frequency: 529 V rms at 30 Hz. At 20 Hz the same flux allows 353 V, about 31 W. The model has linear inductors and says nothing about this; the winder's figure is the one that counts.

**DC unbalance.** The bias trimmers set the two idle currents within 1 or 2 mA, but valves drift and age. A core with no gap at all (a toroid, or interleaved laminations) loses inductance and low-frequency power quickly with a few mA of difference.

## Measurements to ask for

Per transformer: primary inductance (50 Hz, 10 V and 230 V rms), leakage inductance whole primary to secondary and half to half (1 kHz), capacitance primary to secondary and across the primary, DC resistance of each section, turns ratio and tap position, frequency of the first resonance, response at 1 W from 4.5 kohm, power at 30 Hz at the onset of saturation, test voltage applied.

## Other transformers

- **5 kohm, 100 W (Hammond 1650R: 5 kohm centre tapped, 40 % taps, 4-8-16 ohm, 318 mA).** Works without changes: about 54 W at 1 % in the model (61 W at 4 kohm) and somewhat more distortion at normal levels (0.17 % at 37 W against 0.10 %), in exchange for a lower peak cathode current (300 mA against 352 mA) and 30 mA less average B+ current. Rated at 100 W it has margin at 30 Hz.
- **4 kohm toroid (Toroidy TTG-KT88PP: 4 kohm, 43 % taps, 80 W, 12 Hz to 56 kHz, 300 mA; Lp 427 H, leakage 4.58 mH, effective primary capacitance 10.5 nF, 65.5 ohm DC, per the [maker's page](https://sklep.toroidy.pl/en_US/p/TTG-KT88PP-Tube-output-transformer-4kOhm-2xKT88-2x300B-Push-pull-or-similar/563)).** Model with these figures, schematic as drawn: 60 W at 1 %; top phase margin 57 degrees, overshoot 4.7 % into 8 ohm and 5.3 % with 1 uF (better than the default model on capacitive loads); closed-loop response 3.2 Hz to 21 kHz with a 1.6 dB peak. The maker's 56 kHz suggests the 10.5 nF does not sit across the primary as the model puts it: with 3 nF the response is 33 kHz flat. At the bottom the 427 H leaves 34 degrees and 14 dB, low enough to risk breathing after deep bass; raise C16 or C7, C8 before using it. Keep the idle currents matched within 2 or 3 mA.
- **6.6 kohm.** 50 W in the model. Only worth it for a transformer already on the shelf.
- **A secondary other than 8 ohm for the feedback.** R9 and C6 are sized for the 8 ohm terminal. From a 4 ohm tap R9 becomes about 82 k, from 16 ohm about 170 k, and C6 scales the other way.

Check the tap percentage, leakage and inductance of any ready-made part on its own data sheet before ordering; the figures above for commercial parts are from the manufacturer's page or from distributors.

## With the real transformer on the bench

The compensation (R29 15k with C17 180 pF from V1's anode to ground, R9 180k with C6 12 pF) is trimmed on the simulated transformer, so repeat the test on the real one: 10 kHz square wave at about 1 W into 8 ohm, then with 0.1 uF and 1 uF across the load. If the edge rings, raise C17 (22k + 220 pF rings about 7 %, see the spare-triode comparison) and, if that is not enough, R9 (less feedback); a larger C6 makes it worse. The model gives 33 kHz at -3 dB. At the bottom, watch the output with no signal at switch-on and after a deep bass transient: slow breathing at 1 to 3 Hz means too little margin there, cured by a larger C16 (R10 C16 as long as possible) or larger C7 and C8.

## Sources

- [Genalex Gold Lion KT88 data sheet](https://img.audiomania.ru/data/genalex_kt88_gold_lion_matched.pdf): operating conditions, ratings, pinout.
- [Hammond 1650R](https://www.hammfg.com/part/1650R) and the [1650 series listing](https://elcodis.com/parts/895830/1650R.html): 100 W, 5 kohm, 40 % taps.
- [Toroidy TTG-KT88PP at TME](https://www.tme.com/us/en-us/details/ttg-kt88pp/toroidal-transformers/toroidy/): distributor listing.
