import argparse
import os

_x11_env = {name: os.environ.pop(name) for name in ("DISPLAY", "XAUTHORITY") if name in os.environ}
import cv2
import pyzed.sl as sl


parser = argparse.ArgumentParser(description="Calibra la ROI della camera ZED.")
parser.add_argument("--serial", type=int, help="Numero di serie della camera ZED.")
args = parser.parse_args()

is_camera_one = args.serial is not None and args.serial // 10_000_000 in (30, 31, 33)
if is_camera_one and not all(hasattr(sl, name) for name in ("CameraOne", "InitParametersOne")):
    parser.error("questa versione dello ZED SDK non supporta CameraOne")

zed = sl.CameraOne() if is_camera_one else sl.Camera()
init_params = sl.InitParametersOne() if is_camera_one else sl.InitParameters()
init_params.camera_resolution = (
    sl.RESOLUTION.HD4K
    if args.serial is not None and args.serial // 10_000_000 == 31
    else sl.RESOLUTION.AUTO
)
init_params.camera_fps = 15
if args.serial is not None:
    init_params.set_from_serial_number(args.serial)

try:
    err = zed.open(init_params)
finally:
    os.environ.update(_x11_env)

if err > sl.ERROR_CODE.SUCCESS:
    print("Errore apertura ZED:", err)
    raise SystemExit(1)

print("Premi 'q' per uscire")

image = sl.Mat()
runtime_params = None if is_camera_one else sl.RuntimeParameters()
roi = [300, 200, 900, 600]
win_name = "ZED X One - ROI live" if is_camera_one else "ZED - ROI live"
trackbars_created = False


def nothing(_value):
    pass


try:
    while True:
        grab_result = zed.grab() if is_camera_one else zed.grab(runtime_params)
        if grab_result == sl.ERROR_CODE.SUCCESS:
            if is_camera_one:
                zed.retrieve_image(image)
            else:
                zed.retrieve_image(image, sl.VIEW.LEFT)

            frame = cv2.cvtColor(image.get_data(), cv2.COLOR_BGRA2BGR)
            height, width = frame.shape[:2]

            if not trackbars_created:
                roi[0] = min(roi[0], width - 1)
                roi[1] = min(roi[1], height - 1)
                roi[2] = min(roi[2], width - 1)
                roi[3] = min(roi[3], height - 1)
                cv2.namedWindow(win_name, cv2.WINDOW_NORMAL)
                for name, value, maximum in zip(
                    ("X0", "Y0", "X1", "Y1"),
                    roi,
                    (width - 1, height - 1, width - 1, height - 1),
                ):
                    cv2.createTrackbar(name, win_name, value, maximum, nothing)
                cv2.resizeWindow(win_name, min(width, 1280), min(height, 720))
                trackbars_created = True

            x0, y0, x1, y1 = [
                cv2.getTrackbarPos(name, win_name) for name in ("X0", "Y0", "X1", "Y1")
            ]
            scale = min(1280 / width, 720 / height, 1.0)
            preview = cv2.resize(frame, None, fx=scale, fy=scale)
            if x1 > x0 and y1 > y0:
                cv2.rectangle(
                    preview,
                    (round(x0 * scale), round(y0 * scale)),
                    (round(x1 * scale), round(y1 * scale)),
                    (255, 0, 0),
                    2,
                )
            cv2.imshow(win_name, preview)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
finally:
    zed.close()
    cv2.destroyAllWindows()
