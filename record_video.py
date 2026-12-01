import argparse
from datetime import datetime
from pathlib import Path
from typing import Optional

import pyzed.sl as sl


def build_output_path(output: Optional[str]) -> Path:
    if output:
        path = Path(output)
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = Path("recordings") / f"zed_{timestamp}.svo2"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description="Registra una o più camere ZED in file SVO2.")
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="File di output per una camera; con più camere il seriale viene aggiunto al nome.",
    )
    parser.add_argument(
        "--serial",
        type=int,
        action="append",
        help="Seriale della camera da registrare; ripetere l'opzione per più camere.",
    )
    args = parser.parse_args()

    serials = args.serial or [None]
    if any(serial is not None and serial <= 0 for serial in serials):
        parser.error("i seriali devono essere interi positivi")
    if len(set(serials)) != len(serials):
        parser.error("non ripetere lo stesso seriale")

    base_path = build_output_path(args.output)
    cameras = []
    recording_cameras = []

    try:
        for serial in serials:
            zed = sl.Camera()
            init_params = sl.InitParameters()
            # AUTO selects HD1200 on ZED X / ZED X Mini; HD2K is not supported there.
            init_params.camera_resolution = sl.RESOLUTION.AUTO
            init_params.camera_fps = 30
            init_params.depth_mode = sl.DEPTH_MODE.NONE
            init_params.sdk_verbose = 1
            if serial is not None:
                init_params.set_from_serial_number(serial)

            err = zed.open(init_params)
            if err != sl.ERROR_CODE.SUCCESS:
                print(f"Errore apertura ZED {serial or ''}: {err}")
                zed.close()
                return 1
            cameras.append((serial, zed))

        for serial, zed in cameras:
            output_path = base_path
            if len(cameras) > 1:
                output_path = base_path.with_name(
                    f"{base_path.stem}_{serial}{base_path.suffix}"
                )
            recording_params = sl.RecordingParameters(
                str(output_path), sl.SVO_COMPRESSION_MODE.H264
            )
            err = zed.enable_recording(recording_params)
            if err != sl.ERROR_CODE.SUCCESS:
                print(f"Errore avvio registrazione ZED {serial or ''}: {err}")
                return 1
            recording_cameras.append(zed)
            print(f"Registrazione avviata: {output_path}")

        runtime_params = sl.RuntimeParameters()
        print("Premi Ctrl+C per fermare.")

        while True:
            for _, zed in cameras:
                zed.grab(runtime_params)
    except KeyboardInterrupt:
        print("\nStop registrazione richiesto.")
    finally:
        for zed in recording_cameras:
            zed.disable_recording()
        for _, zed in cameras:
            zed.close()
        for serial, _ in cameras:
            print(f"Registrazione salvata per ZED {serial or ''}.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
