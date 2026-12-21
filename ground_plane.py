"""
ground_plane.py - measure bump heights (cm) above the ground with an OAK-D Lite.

How it works
  1. Point the camera at EMPTY ground and press 'c'  -> fits the ground plane (RANSAC) and saves it.
  2. Put an object in the yellow box                 -> shows its height above the plane in cm.
  3. Press 'm' to log a measurement to measurements.csv.

Keys:  c = calibrate plane   m = log measurement   i/j/k/l = move box   q = quit
Tested against the depthai 2.x API (check: python -c "import depthai; print(depthai.__version__)").
"""
import csv, os, time
import numpy as np
import cv2
import depthai as dai

W, H = 640, 480            # OAK-D Lite mono resolution (480P)
AVG_FRAMES = 10            # frames averaged per measurement (reduces stereo noise)
Z_MIN, Z_MAX = 0.3, 3.0    # metres: ignore depth outside this range
PLANE_FILE = "plane.npy"
CSV_FILE = "measurements.csv"

# ---------- camera pipeline ----------
def build_pipeline():
    p = dai.Pipeline()
    left = p.create(dai.node.MonoCamera)
    right = p.create(dai.node.MonoCamera)
    for cam, sock in ((left, dai.CameraBoardSocket.CAM_B), (right, dai.CameraBoardSocket.CAM_C)):
        cam.setResolution(dai.MonoCameraProperties.SensorResolution.THE_480_P)
        cam.setBoardSocket(sock)
        cam.setFps(15)
    stereo = p.create(dai.node.StereoDepth)
    stereo.setDefaultProfilePreset(dai.node.StereoDepth.PresetMode.HIGH_DENSITY)
    stereo.setLeftRightCheck(True)
    stereo.setSubpixel(True)                     # finer depth steps -> better cm resolution
    stereo.initialConfig.setMedianFilter(dai.MedianFilter.KERNEL_7x7)
    left.out.link(stereo.left)
    right.out.link(stereo.right)
    xout = p.create(dai.node.XLinkOut)
    xout.setStreamName("depth")
    stereo.depth.link(xout.input)
    return p

# ---------- geometry ----------
def to_points(depth_mm, K):
    """depth image (mm) -> Nx3 points (m) and the pixel mask they came from."""
    fx, fy, cx, cy = K[0][0], K[1][1], K[0][2], K[1][2]
    z = depth_mm.astype(np.float32) / 1000.0
    v, u = np.indices(z.shape)
    valid = (z > Z_MIN) & (z < Z_MAX)
    x = (u - cx) * z / fx
    y = (v - cy) * z / fy
    pts = np.stack([x[valid], y[valid], z[valid]], axis=1)
    return pts, valid

def fit_plane_ransac(pts, iters=300, thresh=0.01, rng=np.random.default_rng(0)):
    """Return (n, d) with n.p + d = 0, n unit length, oriented so the camera side is positive."""
    if len(pts) > 40000:
        pts = pts[rng.choice(len(pts), 40000, replace=False)]
    best_inliers, best = 0, None
    for _ in range(iters):
        a, b, c = pts[rng.choice(len(pts), 3, replace=False)]
        n = np.cross(b - a, c - a)
        norm = np.linalg.norm(n)
        if norm < 1e-9:
            continue
        n /= norm
        d = -n.dot(a)
        inl = np.abs(pts @ n + d) < thresh
        if inl.sum() > best_inliers:
            best_inliers, best = inl.sum(), inl
    # least-squares refine on inliers
    q = pts[best]
    centroid = q.mean(axis=0)
    _, _, vt = np.linalg.svd(q - centroid)
    n = vt[2]
    d = -n.dot(centroid)
    if d < 0:                       # camera (origin) gives n.0 + d = d  -> make it positive
        n, d = -n, -d
    return n, d, best_inliers / len(pts)

def averaged_depth(q, n=AVG_FRAMES):
    frames = [q.get().getFrame().astype(np.float32) for _ in range(n)]
    stack = np.stack(frames)
    stack[stack == 0] = np.nan
    med = np.nanmedian(stack, axis=0)
    return np.nan_to_num(med, nan=0.0)

# ---------- main ----------
def main():
    plane = np.load(PLANE_FILE) if os.path.exists(PLANE_FILE) else None
    bx, by, bw, bh = W // 2 - 60, H // 2 - 40, 120, 80     # measurement box
    new_csv = not os.path.exists(CSV_FILE)
    with dai.Device(build_pipeline()) as dev, open(CSV_FILE, "a", newline="") as f:
        log = csv.writer(f)
        if new_csv:
            log.writerow(["time", "label", "distance_m", "height_cm_p95", "height_cm_max", "points"])
        K = dev.readCalibration().getCameraIntrinsics(dai.CameraBoardSocket.CAM_C, W, H)
        q = dev.getOutputQueue("depth", maxSize=4, blocking=False)
        print("Point at EMPTY ground and press 'c' to calibrate." if plane is None else "Loaded saved plane.")
        while True:
            depth = averaged_depth(q, 3)                    # light averaging for live view
            view = cv2.applyColorMap(cv2.convertScaleAbs(depth, alpha=255 / 3000), cv2.COLORMAP_JET)
            text = "press c on empty ground"
            if plane is not None:
                n, d = plane[:3], plane[3]
                pts, valid = to_points(depth, K)
                hmap = np.zeros(depth.shape, np.float32)
                hmap[valid] = (pts @ n + d) * 100.0         # cm above ground
                # colour: grey = ground, red = above ground
                above = np.clip(hmap / 5.0, 0, 1)           # 5 cm = full red
                view = np.dstack([np.full_like(above, 90), 90 * (1 - above), 90 + 165 * above]).astype(np.uint8)
                view[~valid] = 0
                box = hmap[by:by + bh, bx:bx + bw][valid[by:by + bh, bx:bx + bw]]
                if box.size > 50:
                    text = f"box height p95 {np.percentile(box, 95):.1f} cm  max {box.max():.1f} cm"
            cv2.rectangle(view, (bx, by), (bx + bw, by + bh), (0, 255, 255), 2)
            cv2.putText(view, text, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.imshow("ground plane", view)
            k = cv2.waitKey(1) & 0xFF
            if k == ord('q'):
                break
            elif k == ord('c'):
                print("Calibrating: keep the ground EMPTY...")
                dep = averaged_depth(q)
                pts, _ = to_points(dep, K)
                n, d, frac = fit_plane_ransac(pts)
                plane = np.append(n, d)
                np.save(PLANE_FILE, plane)
                print(f"Plane saved. Camera height above ground: {d * 100:.1f} cm, "
                      f"tilt down from horizontal: {np.degrees(np.arccos(abs(n[1]))):.1f} deg, inliers {frac:.0%}")
            elif k == ord('m') and plane is not None:
                dep = averaged_depth(q)
                pts, valid = to_points(dep, K)
                n, d = plane[:3], plane[3]
                hmap = np.zeros(dep.shape, np.float32)
                hmap[valid] = (pts @ n + d) * 100.0
                zbox = dep[by:by + bh, bx:bx + bw]
                vbox = valid[by:by + bh, bx:bx + bw]
                box = hmap[by:by + bh, bx:bx + bw][vbox]
                if box.size < 50:
                    print("Not enough valid depth in the box."); continue
                label = input("Label (e.g. 1case_1m): ").strip()
                dist = float(np.median(zbox[vbox])) / 1000.0
                row = [time.strftime("%Y-%m-%d %H:%M:%S"), label, f"{dist:.2f}",
                       f"{np.percentile(box, 95):.2f}", f"{box.max():.2f}", int(box.size)]
                log.writerow(row); f.flush()
                print("Logged:", row)
            elif k in (ord('i'), ord('k'), ord('j'), ord('l')):
                step = 10
                by += -step if k == ord('i') else step if k == ord('k') else 0
                bx += -step if k == ord('j') else step if k == ord('l') else 0
                bx, by = max(0, min(W - bw, bx)), max(0, min(H - bh, by))
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
