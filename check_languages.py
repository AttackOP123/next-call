"""Check that translation and voice work in every language the app offers."""
from app import LANGUAGES, client

api = client()
passed = 0
for name, code in LANGUAGES.items():
    try:
        text = api.text.translate(input="How are you today?", source_language_code="en-IN",
                                  target_language_code=code).translated_text
        audio = api.text_to_speech.convert(text=text, language_code=code,
                                           model="bulbul:v4-flash", speaker="simran_en_customer")
        assert audio.audios
        passed += 1
        print("OK  ", name, text)
    except Exception as error:
        print("FAIL", name, error)
print(f"{passed} of {len(LANGUAGES)} languages work")
