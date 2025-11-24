from .logs import logger
from .contants import MEDIA_DIR
import os
import speech_recognition as sr
from deepmultilingualpunctuation import PunctuationModel
from pydub import AudioSegment
import os
from .llama import ask_llama_model


def chunk_audio_and_save(filename, audio_path, chunk_length=30000):
    audio = AudioSegment.from_mp3(audio_path)
    length_audio = len(audio)
    chunk_paths = []
    for i, chunk in enumerate(range(0, length_audio, chunk_length)):
        chunk_audio = audio[chunk : chunk + chunk_length]
        chunk_path = f"media/{filename}_chunk_{i}.wav"
        chunk_audio.export(chunk_path, format="wav")
        chunk_paths.append(chunk_path)
    return chunk_paths


def transcribe(audio_path):
    r = sr.Recognizer()
    audio = sr.AudioFile(audio_path)

    with audio as source:
        audio_data = r.record(source)

        try:
            result = r.recognize_google(audio_data, language="es-ES")
            return result
        except sr.UnknownValueError:
            raise ValueError("No se pudo entender el audio.")
        except sr.RequestError as e:
            raise ValueError(f"Error con el servicio de reconocimiento: {e}")


def transcribe_audio(filename):
    input_file = f"{MEDIA_DIR}/{filename}_vocals.mp3"
    transcribe_file = f"{MEDIA_DIR}/{filename}_vocals_raw.txt"
    output_file = f"{MEDIA_DIR}/{filename}_vocals.txt"

    if os.path.exists(output_file):
        logger.info(f"File {output_file} already exists, skipping separation")
        return filename

    try:
        transcript = ""
        if os.path.exists(transcribe_file):
            with open(transcribe_file, "r", encoding="utf-8") as f:
                transcript = f.read()
                logger.info(
                    f"File {transcribe_file} already exists, skipping transcription"
                )
        if not transcript:
            chunk_file_paths = chunk_audio_and_save(filename, input_file)
            full_transcript = []
            for i, file_path in enumerate(chunk_file_paths):
                logger.info(f"Transcribing chunk {i+1}/{len(chunk_file_paths)}...")
                transcript = transcribe(file_path)
                full_transcript.append(transcript)
                os.remove(file_path)
            transcript = " ".join(full_transcript)

        logger.info("Adding punctuation to the transcription...")
        with open(output_file, "w", encoding="utf-8") as f:
            model = PunctuationModel()
            punctuated_text = model.restore_punctuation(transcript)
            f.write(punctuated_text)
        return filename
    except Exception as e:
        logger.error(f"Error al transcribir el audio: {e}")


def ask_for_title_resume(text, max_length=50):
    prompt = f"""
        Resume el siguiente texto en {max_length} palabras, mantén puntos claves y se conciso 
        (usa español para la respuesta)(Solo muestra el resumen no agreges comillas o introducciones 
        como 'Aquí te presento el resumen del texto en 10 palabras:'):\n\n{text}
    """
    return ask_llama_model(prompt, task_type="summarize")


def ask_question(filename, question):
    content = open(f"{MEDIA_DIR}/{filename}_vocals.txt", "r", encoding="utf-8").read()
    prompt = f"""
        Responde la siguiente pregunta basándote en el contenido del texto proporcionado. 
        Si la información no está presente en el texto, responde con 'No lo sé'. 
        Sé conciso y directo en tu respuesta. (usa español para la respuesta)
        Texto: {content}
        Pregunta: {question}
    """
    return ask_llama_model(prompt, task_type="qa")


def get_title_from_text(filename):
    input_file = f"{MEDIA_DIR}/{filename}_vocals.txt"
    output_file = f"{MEDIA_DIR}/{filename}_title.txt"

    if os.path.exists(output_file):
        logger.info(f"File {output_file} already exists, skipping title generation")
        return filename

    try:
        with open(input_file, "r", encoding="utf-8") as f:
            transcript = f.read()
            title = ask_for_title_resume(transcript, max_length=10)
            if not title:
                return
            with open(output_file, "w", encoding="utf-8") as title_file:
                title_file.write(title)
                return filename
    except Exception as e:
        logger.error(f"Error al generar el título: {e}")
