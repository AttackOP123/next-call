"""Next Call: turn a voice note about a family call into a follow-up question.

Run:  python next_call.py note.m4a
"""
import json
import os
import sys
from datetime import date

from sarvamai import SarvamAI
from sarvamai.play import save

LANGUAGE = "mr-IN"  # Marathi. Use "hi-IN" for Hindi.

client = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"])


def transcribe(path):
    """Saaras: speech in any supported language -> English text."""
    with open(path, "rb") as audio:
        result = client.speech_to_text.transcribe(
            file=audio, model="saaras:v4", mode="translate"
        )
    return result.transcript


def extract(note):
    """Sarvam 105B: pick out what matters and suggest a question."""
    prompt = f"""Today is {date.today():%A, %d %B %Y}.
Below is a note recorded after a phone call with family.
Reply with JSON only, using these keys:
"events": list of {{"who": str, "what": str, "when": str}}
"question": one short, warm question to ask on the next call
Use only facts from the note. If a date is not said, use "".

Note: {note}"""
    reply = client.chat.completions_v2(
        model="sarvam-105b",
        messages=[{"role": "user", "content": prompt}],
    )
    text = reply.choices[0].message.content
    # The model may wrap the JSON in extra text, so cut out the {...} part
    return json.loads(text[text.find("{"): text.rfind("}") + 1])


def translate(text):
    """Sarvam Translate / Mayura: English -> your language."""
    result = client.text.translate(
        input=text, source_language_code="en-IN", target_language_code=LANGUAGE
    )
    return result.translated_text


def speak(text):
    """Bulbul: read the question aloud into reminder.wav."""
    audio = client.text_to_speech.convert(
        text=text,
        language_code=LANGUAGE,
        model="bulbul:v4-flash",
        speaker="simran_en_customer",
    )
    save(audio, "reminder.wav")


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python next_call.py <audio file>")

    note = transcribe(sys.argv[1])
    print("You said:", note)

    info = extract(note)
    for event in info["events"]:
        print("-", event["who"], "|", event["what"], "|", event["when"])

    question = translate(info["question"])
    print("Ask next time:", question)

    speak(question)
    print("Saved reminder.wav")


if __name__ == "__main__":
    main()
