import streamlit as st
import os
from utils import video, audio, dub, score
from utils.logs import logger
from utils.contants import MEDIA_DIR
from dotenv import load_dotenv
import csv
import base64

load_dotenv()


def local_gif(path):
    with open(path, "rb") as f:
        data = f.read()
        b64 = base64.b64encode(data).decode()
        return f'<img src="data:image/gif;base64,{b64}" alt="animated" style="margin-bottom:10px" />'


def validate_key(key):
    if not key:
        st.error("Por favor, ingresa una clave de acceso.")
        st.stop()

    is_valid = False
    try:
        with open("keys.csv", "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if key == row["key"]:
                    if row["banned"] == "0":
                        is_valid = True
                        break
                    else:
                        st.error(
                            "Clave de acceso inválida o bloqueada. Por favor, intenta de nuevo."
                        )
                        st.stop()
        if is_valid:
            logger.info(f"KEY: {key} - SUCCESS")
            return
    except FileNotFoundError:
        st.error("Archivo de claves no encontrado. Contacta al administrador.")
    except Exception as e:
        st.error(f"Error al validar la clave: {e}")

    if not is_valid:
        st.error("Clave de acceso inválida. Por favor, intenta de nuevo.")
        logger.warning(f"KEY: {key} - FAILED")
        st.stop()


def download_video(url):
    with st.spinner("Descargando video..."):
        filename = video.download_youtube_video(url)
    if filename:
        video_file = f"{MEDIA_DIR}/{filename}.mp4"
        st.text("Video descargado:")
        st.video(video_file)
        return filename
    else:
        st.error("Error al descargar el video.")
        st.stop()


def process_audio(url):
    with st.spinner("Extrayendo audio..."):
        filename = audio.extract_audio(url)
    if filename:
        audio_file = f"{MEDIA_DIR}/" + filename + ".mp3"
        st.text("Audio extraído:")
        st.audio(audio_file)
        return filename
    else:
        st.error("Error al extraer el audio.")
        st.stop()


def extract_vocals(url):
    with st.spinner("Extrayendo voz..."):
        vocals_file = audio.get_vocals(url)
    if vocals_file:
        audio_file = f"{MEDIA_DIR}/" + url + "_vocals.mp3"
        st.text("Voz extraída:")
        st.audio(audio_file)
        return vocals_file
    else:
        st.error("Error al extraer la voz del audio.")
        st.stop()


def transcribe_vocals(url):
    with st.spinner("Transcribiendo voz..."):
        transcript = dub.transcribe_audio(url)
    if transcript:
        st.text("Transcripción:")
        file_url = f"{MEDIA_DIR}/" + transcript + "_vocals.txt"
        with open(file_url, "r", encoding="utf-8") as f:
            transcript_content = f.read()
            st.text(transcript_content[:200] + "...")
        st.markdown(
            f'<a href="data:text/plain;charset=utf-8,{transcript_content}" download="{transcript}_vocals.txt" style="display:inline-block;padding:0.5em 1em;background:#0099ff;color:#fff;border-radius:4px;text-decoration:none;">Descargar transcripción completa</a>',
            unsafe_allow_html=True,
        )
        return transcript
    else:
        st.error("Error al transcribir la voz.")
        st.stop()


def get_transcription_title(url):
    with st.spinner("Generando título..."):
        title = dub.get_title_from_text(url)
        if title:
            title_url = f"{MEDIA_DIR}/" + title + "_title.txt"
            with open(title_url, "r", encoding="utf-8") as f:
                content = f.read()
                st.text("Título:")
                st.text(content)
                try:
                    score_res = score.get_text_score(content)
                    label = score_res[0]["label"]
                    score_value = score_res[0]["score"]
                    if label == "Real":
                        icon = "&#x2705;"  # check mark
                        color = "green"
                    else:
                        icon = "&#x26A0;"  # warning sign
                        color = "yellow"
                    st.markdown(
                        f'<span style="color:{color};">{icon} Puntuación de autenticidad: [{score_value:.4f}] {label}</span>',
                        unsafe_allow_html=True,
                    )
                except Exception as e:
                    icon = "&#x274C;"  # x mark
                    st.markdown(
                        f'<span style="color:red;">{icon} Error al obtener la puntuación de autenticidad: {e}</span>',
                        unsafe_allow_html=True,
                    )
            return title
        else:
            st.error("Error al generar el título.")
            st.stop()


@st.fragment
def render_ask_ui():
    if not "filename" in st.session_state:
        st.error("Por favor, procesa un video primero.")
        return

    if "questions_history" not in st.session_state:
        st.session_state.questions_history = []

    st.subheader("Haz preguntas sobre la transcripción")
    st.markdown(local_gif("utils/images/alabot-1-large.gif"), unsafe_allow_html=True)

    if st.session_state.questions_history:
        st.write("### Preguntas anteriores:")
        for i, qa in enumerate(st.session_state.questions_history):
            with st.expander(f"Pregunta {i+1}: {qa['question'][:50]}..."):
                st.write(f"**Pregunta:** {qa['question']}")
                st.write(f"**Respuesta:** {qa['answer']}")

    with st.form(key="question_form"):
        question = st.text_input("Escribe tu pregunta aquí", key="new_question")
        ask_button = st.form_submit_button("Hacer pregunta")

        if ask_button and question:
            st.markdown(
                local_gif("utils/images/alabot-2-large.gif"), unsafe_allow_html=True
            )
            with st.spinner("Obteniendo respuesta..."):
                answer = dub.ask_question(st.session_state.filename, question)
                st.session_state.questions_history.append(
                    {"question": question, "answer": answer}
                )
                st.rerun(scope="fragment")

    if st.session_state.questions_history:
        if st.button("Limpiar historial de preguntas"):
            st.session_state.questions_history = []
            st.rerun(scope="fragment")


st.markdown(local_gif("utils/images/alabot-0-large.gif"), unsafe_allow_html=True)
with st.form(key="ytform"):
    yt_url = st.text_input(
        "Ingresar una URL de video de YouTube",
        key="yturl",
        value="https://www.youtube.com/watch?v=F1hSnqgC04s",
    )
    key = st.text_input(
        "Ingresar tu clave de acceso",
        key="key",
        type="password",
        value=os.getenv("ACCESS_KEY", ""),
        help="Solicita al administrador de la web una llave de acceso",
    )
    submitted = st.form_submit_button("Procesar video")


if submitted:
    validate_key(key)
    video_filename = download_video(yt_url)
    audio_filename = process_audio(video_filename)
    vocals_filename = extract_vocals(audio_filename)
    transcript_filename = transcribe_vocals(vocals_filename)
    get_transcription_title(transcript_filename)
    st.session_state.filename = transcript_filename
    render_ask_ui()
