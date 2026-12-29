<div align="center">

# 📞 Next Call

**Remember what your family told you, and ask about it next time.**

Sarvam AI Year-End Hackathon · Track: *Call Family More*

[**Live app**](https://next-call-2drx8vaawwwbd3rwhbe4fd.streamlit.app/) · [**Demo video**](https://drive.google.com/file/d/14K6AYVqZzn4tm9sXg1wkLip3ZdESR4mV/view?usp=sharing) · [**Code**](https://github.com/AttackOP123/next-call)

![Next Call home screen](docs/home.png)

</div>

## Contents

[Problem](#the-problem) · [Features](#features) · [Try it](#try-it) · [Architecture](#architecture) · [Sarvam products](#sarvam-products) · [Design](#design) · [Setup](#setup) · [Privacy](#privacy-and-limits)

## The problem

We mean to call home more often. When we do, we forget what was said last time: the doctor visit, the sore knee, the photos we promised to send.

## The solution

Record a short note after a call. Next Call turns it into a warm follow-up question, in your family's language, ready for next time.

## Features

| Area | What you can do |
|---|---|
| Capture | Speak, upload audio, type, or add a photo or PDF |
| Check | Correct the text before the AI uses it |
| Ask | Read and hear a follow-up question in 10 Indian languages |
| Act | See when to call, track promises, set reminders |
| Reply | Draft or dictate a message and share it on WhatsApp |
| Greet | Dub a short video into your family's language |
| Keep | Optional account, call history, backup and restore |

Languages offered: Marathi, Hindi, Bengali, Tamil, Telugu, Kannada, Malayalam, Gujarati, Punjabi and Odia.

## Try it

1. Open the [live app](https://next-call-2drx8vaawwwbd3rwhbe4fd.streamlit.app/).
2. Press **Try an example**.
3. Press **Get my next question**.

No account or microphone is needed.

## Architecture

```mermaid
flowchart TD
    V[Voice or audio file] -->|Saaras| T[Editable note]
    P[Photo or PDF] -->|Document AI| T
    T -->|Sarvam 105B| I[Events, promises, question]
    T -->|Sarvam Prism| U[When to call]
    I -->|Translate| L[Question in your language]
    L -->|Bulbul| S[Spoken question]
    I -->|Gemma on Token Factory| M[Draft message]
    R[Spoken reply] -->|Dictate| M
    G[Video greeting] -->|Dubbing| D[Dubbed video]
    I --> H[(History in SQLite)]
    H --> I
```

## Sarvam products

| Product | Role in Next Call |
|---|---|
| Saaras | Speech to English text |
| Sarvam 105B | Finds events and promises, writes the question |
| Sarvam Prism | Rates urgency and health mentions |
| Mayura / Sarvam Translate | Puts the question in your language |
| Bulbul | Reads the question aloud |
| Token Factory (Gemma) | Drafts a warm message |
| Document AI | Reads invites, prescriptions and notices |
| Dictate | Turns a spoken reply into clean text |
| Content Studio (Dubbing) | Dubs a video greeting |

## Design

- **Glassmorphism:** frosted panels over soft colour gradients.
- **Three tabs:** Home, History and reminders, Account.
- **Human in the loop:** you check the text before it is processed.
- **Graceful fallback:** the question still appears if the urgency check fails.

## Project structure

```text
next-call/
├── app.py               # Streamlit web app
├── accounts.py          # Login and saved notes (SQLite)
├── next_call.py         # Terminal version
├── check_languages.py   # Translation and voice check
├── note.m4a             # Sample voice note
├── requirements.txt
├── .streamlit/config.toml
└── docs/home.png
```

## Setup

You need Python 3.10+ and a [Sarvam API key](https://indus.sarvam.ai/key-management).

```bash
git clone https://github.com/AttackOP123/next-call.git
cd next-call
pip install -r requirements.txt
export SARVAM_API_KEY="your_key"      # PowerShell: $env:SARVAM_API_KEY="your_key"
streamlit run app.py
```

**Deploy:** create an app on [Streamlit Community Cloud](https://share.streamlit.io) with `app.py` as the main file, and add `SARVAM_API_KEY = "your_key"` under Secrets.

Other commands: `python check_languages.py` and `python next_call.py note.m4a`

## Privacy and limits

- Audio, text, photos and videos you submit are sent to Sarvam AI.
- Account passwords are stored as salted hashes. Notes are not encrypted, and a restart can erase them. Do not store sensitive records in this demo.
- Reminders are not sent automatically. They open an email, WhatsApp message or calendar entry for you to confirm.
- Keep recordings under 30 seconds. AI can make mistakes, so check names and dates.
- Each session has a usage limit to protect API credits.

## Roadmap

- Encrypted, permanent storage
- Automatic reminders
