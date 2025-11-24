from transformers import pipeline


def get_text_score(text):
    analyzer = pipeline("text-classification", model="roberta-base-openai-detector")
    result = analyzer(text)
    print(result)
    return result
