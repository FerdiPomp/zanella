import sys
import cv2
import pyzed.sl as sl


def main():
    output_file = "view.png"

    # Crea oggetto camera
    zed = sl.Camera()

    # Parametri iniziali
    init_params = sl.InitParameters()
    init_params.camera_resolution = sl.RESOLUTION.HD2K
    init_params.camera_fps = 15

    # Apri ZED2
    err = zed.open(init_params)
    if err != sl.ERROR_CODE.SUCCESS:
        print(f"Errore apertura ZED: {err}")
        zed.close()
        sys.exit(1)

    # Parametri runtime
    runtime_params = sl.RuntimeParameters()

    # Mat che conterra' l'immagine
    image = sl.Mat()

    # Cattura un singolo frame
    if zed.grab(runtime_params) == sl.ERROR_CODE.SUCCESS:
        # Immagine sinistra rettificata
        zed.retrieve_image(image, sl.VIEW.LEFT)

        # Converte sl.Mat in array NumPy
        frame_rgba = image.get_data()

        # OpenCV salva correttamente in BGR
        frame_bgr = cv2.cvtColor(frame_rgba, cv2.COLOR_RGBA2BGR)

        # Salva immagine
        ok = cv2.imwrite(output_file, frame_bgr)

        if ok:
            print(f"Immagine salvata: {output_file}")
        else:
            print("Errore durante il salvataggio dell'immagine.")
    else:
        print("Errore: frame non acquisito.")

    # Chiudi camera
    zed.close()


if __name__ == "__main__":
    main()