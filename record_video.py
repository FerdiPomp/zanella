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
    parser = argparse.ArgumentParser(description="Registra un file SVO2 da ZED.")
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Percorso file di output (.svo2). Default: recordings/zed_YYYYMMDD_HHMMSS.svo2",
    )
    args = parser.parse_args()

    output_path = build_output_path(args.output)

    zed = sl.Camera()

    init_params = sl.InitParameters()
    #init_params.camera_resolution = sl.RESOLUTION.HD4K
    init_params.camera_resolution = sl.RESOLUTION.HD2K
    init_params.depth_mode = sl.DEPTH_MODE.NEURAL
    init_params.coordinate_units = sl.UNIT.METER
    init_params.sdk_verbose = 1

    err = zed.open(init_params)
    if err != sl.ERROR_CODE.SUCCESS:
        print(f"Errore apertura ZED: {err}")
        return 1

    recording_params = sl.RecordingParameters(
        str(output_path), sl.SVO_COMPRESSION_MODE.H264
    )
    err = zed.enable_recording(recording_params)
    if err != sl.ERROR_CODE.SUCCESS:
        print(f"Errore avvio registrazione SVO: {err}")
        zed.close()
        return 1

    runtime_params = sl.RuntimeParameters()
    print(f"Registrazione avviata: {output_path}")
    print("Premi Ctrl+C per fermare.")

    try:
        while True:
            if zed.grab(runtime_params) != sl.ERROR_CODE.SUCCESS:
                continue
    except KeyboardInterrupt:
        print("\nStop registrazione richiesto.")
    finally:
        zed.disable_recording()
        zed.close()
        print(f"Registrazione salvata: {output_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
