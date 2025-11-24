import os
import requests
from .logs import logger
from dotenv import load_dotenv

load_dotenv()

LLAMA_API_URL = os.getenv("LLAMA_API_URL", "http://localhost:11435/api/generate")


def get_best_model_for_task(task_type="general"):
    """
    Selecciona el mejor modelo según la tarea (sin restricciones de hardware)
    """
    models = {
        "summarize": "llama3.1:8b-instruct-q4_0",  # Mejor para resúmenes complejos
        "qa": "qwen2.5:7b-instruct",  # Superior para preguntas y análisis
        "general": "llama3.1:8b-instruct-q4_0",  # Uso general de alta calidad
    }
    return models.get(task_type, models["general"])


def ask_llama_model(prompt, model=None, task_type="general"):
    if model is None:
        model = get_best_model_for_task(task_type)

    fallback_models = [model, get_best_model_for_task("general")]

    fallback_models = list(dict.fromkeys(fallback_models))

    for attempt_model in fallback_models:
        payload = {"model": attempt_model, "prompt": prompt, "stream": False}
        try:
            logger.info(f"Trying model: {attempt_model}")
            response = requests.post(LLAMA_API_URL, json=payload)
            response.raise_for_status()
            result = response.json()

            if "error" in result:
                logger.warning(
                    f"Model {attempt_model} returned error: {result['error']}"
                )
                continue

            logger.info(f"Successfully used model: {attempt_model}")
            return result.get("response", "No response received from the model.")

        except requests.exceptions.RequestException as e:
            logger.warning(f"Error with model {attempt_model}: {e}")
            if attempt_model == fallback_models[-1]:  # Último modelo en la lista
                logger.error(f"All models failed. Last error: {e}")
                raise e
            continue

    raise Exception("No models available")
