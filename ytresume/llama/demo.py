import requests
import json


def summarize_text(text, model="llama3.1:8b-instruct-q4_0", max_length=100):
    """
    Llama a la API de Ollama para resumir un texto dado.

    Args:
        text (str): Texto a resumir.
        model (str): Modelo de Ollama a utilizar.
        max_length (int): Longitud máxima aproximada del resumen.

    Returns:
        str: Resumen del texto o mensaje de error.
    """
    url = "http://localhost:11435/api/generate"
    prompt = f"Summarize the following text in approximately {max_length} words, keeping the key points concise and clear:\n\n{text}, use Spanish"

    payload = {"model": model, "prompt": prompt, "stream": False}

    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()  # Lanza una excepción si la solicitud falla
        result = response.json()
        return result.get("response", "No response received from the model.")
    except requests.exceptions.RequestException as e:
        return f"Error calling Ollama API: {str(e)}"


# Ejemplo de uso
if __name__ == "__main__":
    with open("demo.txt", "r", encoding="utf-8") as f:
        sample_text = f.read()
    summary = summarize_text(sample_text)
    print("Texto original:")
    print(sample_text)
    print("\nResumen:")
    print(summary)
