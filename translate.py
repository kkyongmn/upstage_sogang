import time
from googletrans import Translator

# Translator 객체 생성
translator = Translator()

def translate_text(text, src='ko', dest='en'):
    try:
        translation = translator.translate(text, src=src, dest=dest)
        return translation.text
    except Exception as e:
        print(f"Translation failed for '{text}': {e}")
        return text