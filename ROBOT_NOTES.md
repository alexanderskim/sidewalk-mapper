# Sidewalk Hazard Mapping Robot: Key Notes

## ⚠️ POWER BANK RULES (INIU P62, 20,000 mAh / 65 W)
Applies when the robot runs on the CART (first time: first cart test drive, target ~Jan 2, 2027).
At the desk, use the official 27 W wall supply instead.

- Every port gives 5V⎓3A (not 5A) → the Pi 5 limits its USB ports to 600 mA → NOT enough for the OAK-D.
- So the OAK-D gets power through the Luxonis Y-adapter from a SECOND port.
- Wiring:
  - Pi 5 → OUT 1
  - OAK-D Y-adapter power lead → OUT 2 (or OUT 3)
  - Y-adapter data lead → Pi blue USB 3 port
- NEVER use OUT 2 + OUT 3 together (15 W combined max). Always OUT 1 + one other.
- Plug in order: camera power first → then Pi power (prevents brief cutout/reboot).
- Runtime: ~60 Wh usable at 5V; Pi + OAK ≈ 10–13 W → about 4–5 hours per charge.

## Camera mount (decided Dec 13 test)
- Height 0.8 m, tilt 45° down, Robotics preset.
- Camera height = cart deck height + mast height (600 mm 2020 extrusion).
- Stack: mast → K&F ball head (tilt, set 45° with Klein gauge) → K&F Arca plate → SmallRig HawkLock clamp → HawkLock plate → OAK-D.
- ⚠️ Height check (Dec 20): deck (~20 cm?) + 60 cm mast + head stack (~12–15 cm) ≈ 92–95 cm at the lens, not 80. Measure the cart deck, then either cut the mast shorter or retest at the real height.

## Pi 5 (set up Dec 20)
- Raspberry Pi OS 64-bit (Debian 13 trixie), hostname `robot`, SSH on, Pi Connect off. Updated; idle 41.7 °C, throttled=0x0.
- Next: depthai 2.x on the Pi (trixie = Python 3.13 → may need a Python 3.11 venv via uv).

## Height measurement (ground_plane.py, Dec 20 test)
- Use p95 height in the box, NOT max (max gives false hazards).
- Candidate hazard rule: p95 ≥ 1.0 cm (½-in lip detected at 1.0 m and 1.5 m indoors). Not yet tested outdoors.
- Known weaknesses: glare / glossy surfaces → depth dropout or under-reading → keep the line laser.

## Ordered
- Dec 20, Amazon, ≈ $23.82 + tax, arriving Tue Dec 22. For wiring the laser + hall sensor to the Pi GPIO.
  - ELEGOO 120pcs Dupont jumper wires (M-F / M-M / F-F, 8 in / 20 cm), $6.28
  - ELEGOO 3-pack 830-point breadboards, $9.59
  - Adafruit 2028 Pi T-Cobbler Plus (40-pin GPIO breakout + ribbon cable), $7.95. Pi 5 case lid must come off to plug in the ribbon.

## Still open
- Cart (base + wheels): which one?
- Ball head thread size (1/4"-20 or 3/8"-16).
- Outdoor sidewalk retest (dry + wet), and a distance sweep (1.0 / 1.25 / 1.5 / 2.0 m).
