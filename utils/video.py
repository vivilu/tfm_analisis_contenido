import streamlit as st
import re
import hashlib
import os
from pytubefix import YouTube
import logging
import time
from .logs import logger
from .contants import MEDIA_DIR


def download_youtube_video(url):
    filename = hashlib.md5(url.encode()).hexdigest()

    output_file = f"{MEDIA_DIR}/{filename}.mp4"

    if os.path.exists(output_file):
        logger.info(f"File {output_file} already exists, skipping download")
        return filename

    try:
        logger.info(f"Downloading video from URL: {url}")
        yt = YouTube(url, use_oauth=False, allow_oauth_cache=True)
        streams = (
            yt.streams.filter(progressive=True, file_extension="mp4")
            .order_by("resolution")
            .desc()
        )
        stream = streams.first()
        if not stream:
            stream = yt.streams.filter(file_extension="mp4").first()
        if not stream:
            stream = yt.streams.first()
        if not stream:
            raise Exception("No available streams found")

        logger.info(f"Selected stream: {stream.resolution} - {stream.mime_type}")
        logger.info("Downloading...")

        os.makedirs(MEDIA_DIR, exist_ok=True)

        stream.download(output_path=MEDIA_DIR, filename=f"{filename}.{stream.subtype}")

        if stream.subtype != "mp4":
            original_file = f"{MEDIA_DIR}/{filename}.{stream.subtype}"
            os.system(f"ffmpeg -i '{original_file}' '{output_file}' -y")
            os.remove(original_file)

        logger.info("Download complete! - Saved to " + output_file)
        return filename

    except Exception as e:
        logger.error(f"Error downloading video: {str(e)}")
        st.error(f"Error al descargar el video: {str(e)}")
        return None
