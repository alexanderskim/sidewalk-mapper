# Build Log

## Week of Nov 29, 2026

*(Written that week; forgot to upload. Backed up Dec 6.)*

**Hours:** 4

**Goal this week:** buy core parts, start outreach, set up project tracking

**Done:**
- Researched existing work: found crowdsourced accessibility maps (Project Sidewalk, Wheelmap) and commercial LiDAR survey services (DeepWalk, Daxbot).
- Used an AI assistant to help find and summarize sources, including a 2015 Georgia Tech / GDOT sidewalk study that could not automate width measurement from ordinary video (plan to read the full report over winter break).
- Chose a depth camera (OAK-D Lite) to measure lip height and clear width directly.
- Bought at Micro Center: Raspberry Pi 5 (4 GB), official 27 W power supply, official case, Lexar 64 GB microSD (V30), USB-C SD reader, 3.3 ft USB-C 10 Gbps cable.
- Emailed Fairfax County for their sidewalk condition assessment data (to validate my measurements).
- Emailed GMU ORIA to ask whether user feedback sessions need IRB review.

**What broke / problems:**
- Started about a week behind schedule because of Thanksgiving break + sickness.
- Found the OAK-D Lite can draw more power than a Raspberry Pi 5 supplies over USB; plan to add a Luxonis Y-adapter.

**How I fixed it (or what I'll try):**
- Caught up on overdue tasks this week; got better from sickness; camera test may move from Dec 7 to ~Dec 10.

**Numbers / results:**
- None yet.

**Next week:**
- Set up Raspberry Pi OS and install DepthAI on my Mac.
- Order the OAK-D Lite, caliper, and angle gauge.
- Run the shim test once the camera arrives.

**Notes:**
- Studying for a chem exam (Dec 3) and 3 finals (through Dec 15), so project work is limited to the camera test until then.
- Priority during exams: set up the Raspberry Pi and run the camera shim test. Coding and building the cart move to winter break.

---

## Week of Dec 6, 2026

**Hours:** ~3

**Goal this week:** get the camera, finalize the parts list, order remaining parts

**Done:**
- Ordered OAK-D Lite, Luxonis Y-adapter, caliper, and angle gauge (Dec 3).
- OAK-D Lite depth camera arrived (Dec 6); box checked for damage, stored until the shim test.
- Finalized the full v1 parts list (IMU, GPS + antenna, power bank, hall sensor + magnets, line laser, extrusion + mount hardware, cart).

**What broke / problems:**
- Parts order slipped one day (finals studying).

**How I fixed it (or what I'll try):**
- Rescheduled to Mon Dec 7; tripod/clamp prioritized so the Dec 11 shim test stays on track.

**Numbers / results:**
- None yet.

**Photos:** [photos/2026-12-06/](photos/2026-12-06/)

**Next week:**
- Mon Dec 7: order the remaining parts (tripod/clamp needed before the Dec 11 shim test).
- Fri Dec 11: camera shim test on a tripod at 0.6 m and 0.8 m, tilted 30–45° down (go/no-go).
- Install DepthAI on my Mac.
- Sat Dec 12: Raspberry Pi setup + one CAD tutorial.

**Notes:**
- Finals week (exams Dec 9–15): robot work limited to small tasks; full build resumes Dec 16.
- VFOIA request to Fairfax County DPWES for the sidewalk condition survey: waiting on a reply.

---

## Week of Dec 13, 2026: Camera shim test (by eye, depthai-viewer)

**Hours:** ~3

**Goal this week:** run the camera shim test (go/no-go): can the camera alone see a ½-inch lip?

**Done:**
- Installed DepthAI and depthai-viewer on the Mac (Python 3.11 venv).
- Ran the camera shim test on Dec 13 (planned for Fri Dec 11).
  - **Setup:** OAK-D Lite on the K&F tripod, driveway, depthai-viewer on the Mac.
  - **Angle:** Klein digital angle gauge. **Height:** ground to lens center.
  - **Lips:** Blu-ray cases ≈1.3 cm (½ in) each, in stacks of 1, 2 and 3.

**Numbers / results:**

| Config | 1 m | 2 m | Notes |
|---|---|---|---|
| #1: 0.6 m @ 30.3°, Robotics preset | 1 ✗, 2 ~✓ faint, 3 ✓ | 3 ✗ | Smooth, no holes |
| #4: 0.8 m @ 45°, Robotics preset | 1 ✗, 2 ~✓ faint, 3 ✓ | out of frame | Whole frame is ground |

- **Look-ahead at #4:** measured 1.66 m (65.25 in), which gives a vertical FOV ≈ 38° (calculated).
- Configs #2 and #3 were not tested. Their predicted look-ahead from the FOV calculation is ≈1.2 m and ≈4.1 m.

**What broke / problems:**
- ½-in (ADA) lips were not reliably detected by eye at 1 m. Camera-only lip limit by eye ≈ 2.6 cm at 1 m.
- **Preset test at #4, 1 m:** High Detail drew a depth-edge line at 1 case **and** at a flat white sheet of paper (a 0 cm control). So the edge line comes from color contrast, not height. That's a false positive.
- The shim test ran 2 days late (Dec 13 instead of Dec 11), and the Raspberry Pi setup planned for Dec 12 slipped to Dec 20.
- CAD tutorial (planned for Dec 12) not done yet.

**How I fixed it (or what I'll try):**
- Rejected the High Detail preset; kept the Robotics preset.
- Mount choice: 0.8 m @ 45° (for a mapping cart, close-range resolution matters more than look-ahead).
- Add a red line laser for small lips.
- Replace judging by eye with a Python ground-plane fit that measures bump heights in cm. (Done Dec 20, see below.)

**Next week:**
- Write the ground-plane fit script and measure the same cases in cm.
- Set up the Raspberry Pi.

---

## Week of Dec 20, 2026: Pi 5 setup, camera mount, ground-plane height test

**Hours:** ~6

**Goal this week:** set up the Pi, build the camera mount, and measure lip heights in cm instead of by eye

### 1. Raspberry Pi 5 setup
- Raspberry Pi 5 (4 GB) in the official case with fan, 27 W official PSU, 64 GB microSD.
- Flashed Raspberry Pi OS 64-bit (Debian 13 "trixie") with Raspberry Pi Imager: hostname `robot`, SSH on, Raspberry Pi Connect off.
- Connected over SSH from the Mac and ran a full system update (0 packages pending afterward).
- Health check at idle: **41.7 °C**, `get_throttled = 0x0` (no under-voltage or thermal throttling).
- Not done yet: installing depthai on the Pi. Trixie ships Python 3.13, so depthai 2.x may need a Python 3.11 environment.

### 2. Camera mount
Stack: **OAK-D Lite → SmallRig HawkLock quick-release plate → HawkLock clamp → K&F Arca plate → K&F ball head → tripod**
- The OAK-D Lite has one ¼"-20 socket on its underside. The HawkLock plate's anti-twist pins stopped the plate from sitting flat, so I removed them.
- The camera now clicks on and off in a couple of seconds, so it can move between the test tripod and the robot's mast without re-screwing.
- Test position: tilted down about 45°, lens about 75–80 cm above the floor.

### 3. Method: `ground_plane.py`
Goal: turn stereo depth into a **height in cm above the ground**, instead of judging lips by eye in the viewer (which is what the Dec 13 test did).
1. **Depth:** OAK-D Lite mono pair at 640×480 and 15 fps. StereoDepth uses the HIGH_DENSITY preset, left-right check, subpixel, and a 7×7 median filter.
2. **Calibrate (`c`):** on empty floor, fit a plane to the 3-D points with RANSAC (300 iterations, 1 cm inlier threshold), then refine it with SVD. The plane is saved to `plane.npy`.
3. **Measure (`m`):** take the per-pixel median over 10 frames. Height = signed distance of each point to the plane. The script logs **p95** and **max** height inside a 120×80 px box to `measurements.csv`.

**Calibration result:** camera height **74.8 cm**, tilt **47.1°** down, **89% inliers** (a good plane fit).

### 4. Test setup
- Indoors, on **glossy polished hardwood**, tripod legs taped down.
- Tape marks on the floor at **1.0 m** and **1.5 m** from the point directly under the lens.
- The `distance` column is the median depth along the camera's line of sight, so it reads more than the floor distance: about 1.25 m at the 1.0 m mark and about 1.5 m at the 1.5 m mark.
- Objects:
  - Blu-ray cases, **½ in = 1.27 cm** each (measured), in stacks of 1, 2 and 3 → 1.27 / 2.54 / 3.81 cm. **One case = a ½-inch lip, the ADA vertical-change limit.**
  - A flat sheet of paper (≈0 cm).
  - A phone screen-up, ⅞–1 in (2.2–2.5 cm) with its case.
- 5 readings per setup. Full data: `data/2026-12-20_measurements.csv`.

### 5. Results: improved lighting (lighting B)
Values are the p95 height in cm: mean ± standard deviation of 5 readings.

| Setup | True (cm) | 1.0 m mark | Error | 1.5 m mark | Error |
|---|---|---|---|---|---|
| Empty floor (noise) | 0 | 0.46 ± 0.06 | — | 0.69 ± 0.03 | — |
| 1 case (½ in) | 1.27 | 1.33 ± 0.03 | +0.06 | 1.21 ± 0.02 | −0.06 |
| 2 cases | 2.54 | 2.44 ± 0.02 | −0.10 | 2.59 ± 0.00 | +0.05 |
| 3 cases | 3.81 | 3.61 ± 0.01 | −0.20 | 3.99 ± 0.06 | +0.18 |

**Edge cases at the 1.0 m mark:**

| Object | True (cm) | p95 (cm) | Note |
|---|---|---|---|
| Paper | ≈0 | 0.63 ± 0.02 | +0.17 above bare floor (curl or textureless surface); well below a ½-in lip |
| Phone, glossy screen | 2.2–2.5 | 0.81 ± 0.09 | **Under-read by about 65%; would be missed** |
| Phone, screen covered with a sticky note | 2.2–2.5 | 1.40 ± 0.03 | Better and 3× steadier, but still about 40% low |

### 6. Results: original lighting with ceiling-light glare (lighting A), 1.0 m only

| Setup | True (cm) | p95 (cm) | Error |
|---|---|---|---|
| Empty floor | 0 | 0.48 ± 0.03 | — |
| 1 case | 1.27 | 1.27 ± 0.05 | 0.00 |
| 2 cases | 2.54 | 2.31 ± 0.04 | −0.23 |
| 3 cases | 3.81 | 3.56 ± 0.02 | −0.25 |

### 7. Findings
1. **A ½-inch lip was separated from flat floor in every reading** at both distances. The lowest 1-case reading (1.18 cm at 1.5 m) was above the highest empty-floor reading (0.73 cm). On Dec 13, judging by eye in the viewer, I could not reliably see 1 case at 1 m. Fitting a plane and averaging frames made the difference. The surfaces differ (driveway then, indoor floor now), so this still needs an outdoor retest.
2. **Matte objects: height error ≤ 0.25 cm (2.5 mm)** in every condition tested.
3. **Glare causes depth dropout.** Ceiling lights reflecting off the glossy floor created large no-depth areas. The case at 1.5 m became partly invisible (p95 0.55 cm for a 1.27 cm case). Turning off the lights in front of the camera fixed it. **Wet pavement will likely behave the same way.**
4. **Glossy objects get under-measured.** The phone (≈1 in tall) read 0.81 cm and would fall under a 1.0 cm hazard threshold. Covering the screen raised the reading to 1.40 cm. Changing only the surface had a large effect, so glossiness is a major cause, but not the only one.
5. **Use p95, not max.** On empty floor, max reached 1.0–2.0 cm, enough to call a flat floor a ½-in hazard. With objects or glare in the box, max spiked to 9–46 cm. p95 stayed stable.
6. **The bias depends on distance.** Tall stacks read low at 1.0 m (slope ≈ 0.90) but high at 1.5 m (slope ≈ 1.09). A single correction factor would be wrong, so I'm not applying one yet.
7. **A candidate rule:** flag p95 ≥ 1.0 cm. In this session it caught every matte ½-in or taller stack and never flagged empty floor or paper. **It missed the glossy phone.** This is one indoor session, so it's a candidate rule, not a proven one.
8. **The laser is still needed.** The camera alone fails on glossy surfaces, which is exactly where a line laser helps. This keeps the red line laser in the design.

### 8. Data-quality notes (all rows kept in the CSV)
- `empty_1.0m`, `empty_1.5m`, `empty_1.5m_v2`: a case was left in view → **discarded**. The `v3` (lighting A) and `v4` (lighting B) baselines are the valid ones.
- `1case_1.5m`: bare case under glare; the box also touched the far edge of the frame (max 9–12 cm) → **not used**.
- `1case_1.5m_v2`: case inside a glare dead zone → **not used** (that's finding 3).
- The row labeled `5` is a 3-case reading at 1.5 m (4.04 cm) with a typo in its label; it's left out of the averages.
- The 1.0 m tests were run under both lightings. The 1.5 m tests were run only under lighting B.

### 9. Next steps
- Retest outdoors on a real sidewalk in daylight, dry and then wet.
- Measure one object at 1.0 / 1.25 / 1.5 / 2.0 m to map the distance-dependent bias.
- Treat no-depth holes as "suspicious" instead of ignoring them.
- Install depthai on the Pi and run `ground_plane.py` there.
- Cart build. The real lens height will be deck + 60 cm mast + head ≈ 90+ cm, so retest at that height.
- Order jumper wires and a breadboard (for the hall sensor).

### Photos
![Test setup: tripod, tape marks at 1.0 m and 1.5 m, 3-case stack](docs/img/2026-12-20_setup.jpg)
*Test setup: OAK-D Lite at about 75 cm and 47° down, tripod legs taped, 3-case stack (3.81 cm) near a floor tape mark.*

![3-case stack, side view](docs/img/2026-12-20_3case.jpg)
*3 cases = 3.81 cm (1½ in). One case = ½ in, the ADA vertical-change limit.*

![Ceiling-light glare on the glossy floor](docs/img/2026-12-20_glare.jpg)
*Lighting A: ceiling-light glare on the glossy floor. These bright patches showed up as no-depth (black) areas in the depth view (finding 3).*

![Live height view during the paper test](docs/img/2026-12-20_live_view.jpg)
*Live view from `ground_plane.py` during the paper test: gray = floor, red = height above the fitted plane, yellow box = measurement area.*
