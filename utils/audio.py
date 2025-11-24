from moviepy import VideoFileClip
from .logs import logger
from .contants import MEDIA_DIR
import os
import subprocess
import tempfile
import shutil
import numpy as np
import torch


def extract_audio(filename):
    output_file = f"{MEDIA_DIR}/{filename}.mp3"

    if os.path.exists(output_file):
        logger.info(f"File {output_file} already exists, skipping download")
        return filename

    try:
        video_file = f"{MEDIA_DIR}/{filename}.mp4"
        video = VideoFileClip(video_file)
        video.audio.write_audiofile(output_file)
        video.close()
        logger.info(f"Audio extraído y guardado en: {output_file}")
        return filename
    except Exception as e:
        logger.error(f"Error al extraer el audio: {e}")


def get_vocals(filename):
    input_file = f"{MEDIA_DIR}/{filename}.mp3"
    output_file = f"{MEDIA_DIR}/{filename}_vocals.mp3"

    if os.path.exists(output_file):
        logger.info(f"File {output_file} already exists, skipping separation")
        return filename

    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            logger.info(f"Separando vocales usando Demucs: {input_file}")

            device = "cuda" if torch.cuda.is_available() else "cpu"
            logger.info(f"Using device: {device}")

            cmd = [
                "python",
                "-m",
                "demucs",
                "--out",
                temp_dir,
                "--two-stems",
                "vocals",
                "--mp3",
                "--device",
                device,
                input_file,
            ]

            subprocess.run(cmd, check=True)

            demucs_vocals = os.path.join(temp_dir, "htdemucs", filename, "vocals.mp3")

            if os.path.exists(demucs_vocals):
                shutil.copy2(demucs_vocals, output_file)
                logger.info(f"Vocales extraídas y guardadas en: {output_file}")
                return filename
            else:
                logger.error("No se encontró el archivo de vocales generado por Demucs")
                return None

    except Exception as e:
        logger.error(f"Error al separar las vocales con Demucs: {e}")
