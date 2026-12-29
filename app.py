import base64
import html
import json
import os
import time
from datetime import date, timedelta
from urllib.parse import quote

import streamlit as st

import accounts
from sarvamai import SarvamAI

LANGUAGES = {
    "मराठी (Marathi)": "mr-IN", "हिन्दी (Hindi)": "hi-IN", "বাংলা (Bengali)": "bn-IN",
    "தமிழ் (Tamil)": "ta-IN", "తెలుగు (Telugu)": "te-IN", "ಕನ್ನಡ (Kannada)": "kn-IN",
    "മലയാളം (Malayalam)": "ml-IN", "ગુજરાતી (Gujarati)": "gu-IN",
    "ਪੰਜਾਬੀ (Punjabi)": "pa-IN", "ଓଡ଼ିଆ (Odia)": "od-IN",
}
MAX_QUESTIONS = 10  # protects your API credits on the public link

st.set_page_config(page_title="Next Call", page_icon="📞")
st.markdown("""<style>
.letter{background:#D6E8F7;color:#10263F;border-radius:4px;padding:0 0 1.2rem;margin:.5rem 0 1rem}
.stripe{height:8px;background:repeating-linear-gradient(135deg,#C8372D 0 14px,#fff 14px 22px,#1F4E8C 22px 36px,#fff 36px 44px)}
.letter p{margin:1rem 1.4rem 0}.letter .q{font-size:1.6rem;line-height:1.5}
.hero{background:linear-gradient(120deg,#173B63,#1F5F8B 60%,#C8372D);border-radius:16px;padding:1.4rem;margin-bottom:1rem}
.hero h1,.hero p{color:#fff;margin:0;padding:0 0 .5rem}
.hero>span{display:inline-block;background:#fff;color:#173B63;border-radius:99px;padding:.2rem .8rem;margin:.3rem .3rem 0 0;font-size:.85rem}
.stButton button,.stDownloadButton button{border-radius:99px}

.stApp{background:radial-gradient(circle at 8% 10%,#FFD9A8 0,transparent 32%),radial-gradient(circle at 92% 18%,#BFE3FF 0,transparent 36%),radial-gradient(circle at 50% 100%,#FFC9D2 0,transparent 42%),#FFF8F1;background-attachment:fixed}
header[data-testid="stHeader"]{background:transparent}
.block-container{background:rgba(255,255,255,.88);border-radius:24px;padding:2rem 2rem 3rem;margin:3.5rem auto 2rem;box-shadow:0 18px 50px rgba(23,59,99,.14)}
.hero{background-size:220% 220%!important;animation:flow 9s ease infinite;text-align:center;box-shadow:0 10px 26px rgba(23,59,99,.28)}
.hero>span{animation:bob 3s ease-in-out infinite}.hero>span:nth-of-type(2){animation-delay:.4s}.hero>span:nth-of-type(3){animation-delay:.8s}
@keyframes flow{0%,100%{background-position:0 50%}50%{background-position:100% 50%}}
@keyframes bob{50%{transform:translateY(-4px)}}
h3{color:#173B63;border-left:5px solid #E8743B;padding-left:.7rem!important;border-radius:3px}
[data-testid="stExpander"] details{background:#fff;border:1px solid #E3EAF2;border-radius:14px}
.stButton button,.stDownloadButton button,.stLinkButton a{border-radius:99px;transition:transform .15s,box-shadow .15s}
.stButton button:hover,.stDownloadButton button:hover,.stLinkButton a:hover{transform:translateY(-2px);box-shadow:0 8px 18px rgba(23,59,99,.18)}
.stButton button[kind="primary"]{background:linear-gradient(90deg,#E8743B,#C8372D);border:0;color:#fff}
.letter{box-shadow:0 10px 24px rgba(31,78,140,.18);overflow:hidden}
@media (max-width:640px){.block-container{padding:1.2rem 1rem 2rem;margin-top:3rem;border-radius:16px}}
@media (prefers-reduced-motion:reduce){.hero,.hero>span{animation:none}}

.stApp{background:radial-gradient(circle at 12% 15%,#FF9A62 0,transparent 30%),radial-gradient(circle at 88% 22%,#4FB3FF 0,transparent 36%),radial-gradient(circle at 25% 85%,#B388FF 0,transparent 36%),radial-gradient(circle at 85% 88%,#FF7AA8 0,transparent 32%),#E9EEFF;background-attachment:fixed}
.block-container,[data-testid="stExpander"] details,[data-testid="stMetric"]{background:rgba(255,255,255,.48);backdrop-filter:blur(18px) saturate(150%);-webkit-backdrop-filter:blur(18px) saturate(150%);border:1px solid rgba(255,255,255,.75);box-shadow:0 8px 32px rgba(31,45,90,.16)}
[data-testid="stMetric"]{border-radius:16px;padding:.8rem 1rem}
.hero{background:linear-gradient(120deg,rgba(23,59,99,.9),rgba(31,95,139,.78),rgba(200,55,45,.82));border:1px solid rgba(255,255,255,.5)}
.letter{background:rgba(214,232,247,.7);border:1px solid #fff;border-radius:16px}
[data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea{background:rgba(255,255,255,.75)}
.hero h1 span{color:#fff}

.hero{background:rgba(255,255,255,.35)!important;backdrop-filter:blur(20px);animation:none;border:1px solid rgba(255,255,255,.8);box-shadow:0 6px 24px rgba(31,45,90,.1)}
.hero h1,.hero h1 span,.hero p{color:#1B2A44!important}.hero h1{font-weight:600}
.hero>span{background:rgba(255,255,255,.6);color:#1B2A44;animation:none}
h3{border-left:0;padding-left:0!important;font-weight:600}
</style>""", unsafe_allow_html=True)

state = st.session_state
state.setdefault("history", {})
state.setdefault("promises", [])
state.setdefault("count", 0)


def client():
    key = os.environ.get("SARVAM_API_KEY") or st.secrets["SARVAM_API_KEY"]
    return SarvamAI(api_subscription_key=key)


def transcribe(audio):
    audio.seek(0)
    return client().speech_to_text.transcribe(file=audio, model="saaras:v4", mode="translate").transcript


def ask(note, person, code):
    api = client()
    past = state.history.get(person, [])[-5:]
    prompt = f"""Today is {date.today():%A, %Y-%m-%d}. A note recorded after a call with {person}.
Earlier calls: {json.dumps(past)}
New note: {note}
Reply with JSON only:
{{"events": [{{"what": str, "date": "YYYY-MM-DD or empty"}}],
"promises": [things the caller promised to do, as short strings],
"question": "one short warm question to ask {person} next time, following up on the new note or an unresolved earlier item"}}
Use only facts given above. Never invent a date."""
    reply = api.chat.completions_v2(model="sarvam-105b", messages=[{"role": "user", "content": prompt}])
    text = reply.choices[0].message.content
    info = json.loads(text[text.find("{"): text.rfind("}") + 1])
    info["local"] = api.text.translate(input=info["question"], source_language_code="en-IN",
                                       target_language_code=code).translated_text
    speech = api.text_to_speech.convert(text=info["local"], language_code=code,
                                        model="bulbul:v4-flash", speaker="simran_en_customer")
    info["audio"] = base64.b64decode("".join(speech.audios))
    info["person"] = person
    return info


def triage(note):
    """Sarvam Prism: how soon to call, and is health a concern?"""
    reply = client().decisions.create(model="sarvam-prism", state=note, questions={
        "soon": {"type": "choice", "instructions": "How soon should the caller ring this family member again?",
                 "criteria": {"today": "Something urgent or worrying", "this_week": "An event or issue in the next few days",
                              "relaxed": "Ordinary news, nothing pressing"}},
        "health": {"type": "noul", "instructions": "Does the note mention a health concern?"}})
    return reply.answers["soon"].choice, reply.answers["health"].noul


def draft_message(info, code):
    """Token Factory (open-weight Gemma) writes it, Translate localises it."""
    api = client()
    prompt = (f"Write a warm two-sentence text message to {info['person']} based on this question: "
              f"{info['question']} Reply with the message only. Add no new facts.")
    reply = api.chat.completions_v2(model="gemma4", messages=[{"role": "user", "content": prompt}])
    return api.text.translate(input=reply.choices[0].message.content.strip(), source_language_code="en-IN",
                              target_language_code=code).translated_text


def read_document(doc):
    """Sarvam Document AI: a photo or PDF -> its text."""
    api = client()
    job = api.doc_ai.parse(file=[(doc.name, doc.getvalue(), doc.type)])
    for _ in range(45):
        status = api.doc_ai.get_status(job.job_id).status
        if status in ("completed", "partially_completed"):
            break
        if status in ("failed", "rejected"):
            raise RuntimeError("The document could not be read.")
        time.sleep(2)
    else:
        raise TimeoutError("Reading took too long. Try a smaller, clearer photo.")
    found = []

    def walk(item):
        if isinstance(item, dict):
            if isinstance(item.get("text"), str):
                found.append(item["text"])
            for value in item.values():
                walk(value)
        elif isinstance(item, list):
            for value in item:
                walk(value)

    walk(api.doc_ai.get_results(job.job_id).model_dump())
    return " ".join(found)[:1500]


def dictate(audio):
    """Sarvam Dictate: speech -> clean text without fillers."""
    audio.seek(0)
    return client().dictate.transcribe(file=audio).text


def start_dubbing(video, code):
    """Sarvam Content Studio: dub a short family video into another language."""
    api = client()
    job = api.dubbing.create(source_language_code="auto",
                             target_language_codes=["or-IN" if code == "od-IN" else code],
                             export_options=["video"], voice_cloning=False).data
    video.seek(0)
    api.dubbing.upload(job.upload_url, video, content_type=video.type).raise_for_status()
    api.dubbing.start(job.job_id)
    return job.job_id


def calendar_file(person, event):
    """A one-day calendar reminder for the day after the event."""
    day = date.fromisoformat(event["date"]) + timedelta(days=1)
    what = event["what"].replace("\n", " ").replace(",", "\\,").replace(";", "\\;")
    return "\r\n".join([
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Next Call//EN", "BEGIN:VEVENT",
        f"UID:{day:%Y%m%d}-{abs(hash(person + what))}@nextcall",
        f"DTSTAMP:{date.today():%Y%m%d}T000000Z", f"DTSTART;VALUE=DATE:{day:%Y%m%d}",
        f"SUMMARY:Call {person}: {what}", "END:VEVENT", "END:VCALENDAR", ""])


st.markdown('<div class="hero"><h1>📞 Next Call</h1><p>Remember what they told you. Ask about it next time.</p>'
            '<span>🎙️ Speak</span><span>💬 Get a question</span><span>❤️ Stay close</span></div>',
            unsafe_allow_html=True)

if state.history:
    a, b, c = st.columns(3)
    a.metric("Family members", len(state.history))
    b.metric("Calls noted", sum(len(v) for v in state.history.values()))
    c.metric("Open promises", sum(not p["done"] for p in state.promises))

left, right = st.columns(2)
person = left.text_input("Who did you call?", "Aai").strip()
language = right.selectbox("Question language", LANGUAGES)

def load_example():
    state.note = ("I spoke to Aai today. She has a doctor visit on Friday. "
                  "Baba's knee is hurting. I promised to send them the family photos.")


home, past, account = st.tabs(["🏠 Home", "🕘 History & reminders", "👤 Account"])


def reset(data):
    state.history, state.promises = data.get("history", {}), data.get("promises", [])
    for key in ["result", "note"] + [k for k in state if str(k).startswith("p") and str(k)[1:].isdigit()]:
        state.pop(key, None)


with account:
    if state.get("user"):
        st.subheader(f"Hello, {state.user}")
        a, b, c = st.columns(3)
        a.metric("Family members", len(state.history))
        b.metric("Calls noted", sum(len(v) for v in state.history.values()))
        c.metric("Promises kept", sum(p["done"] for p in state.promises))
        if st.button("Log out"):
            state.user = None
            reset({})
            st.rerun()
        if st.checkbox("I want to delete my account and notes") and st.button("Delete account"):
            accounts.delete(state.user)
            state.user = None
            reset({})
            st.rerun()
    else:
        st.caption("Optional. Demo accounts can be erased when the app restarts, so keep a backup. "
                   "Don't reuse an important password.")
        name = st.text_input("Username (3+ characters)").strip().lower()
        password = st.text_input("Password (8+ characters)", type="password")
        a, b = st.columns(2)
        if a.button("Log in", disabled=state.get("tries", 0) >= 5):
            data = accounts.login(name, password)
            if data is None:
                state.tries = state.get("tries", 0) + 1
                st.error("Wrong username or password.")
            else:
                state.user = name
                reset(data)
                st.rerun()
        if b.button("Create account"):
            if accounts.register(name, password):
                state.user = name
                st.rerun()
            else:
                st.error("That username is taken, or the details are too short.")
    saved = st.file_uploader("Restore a backup", type="json")
    if saved and state.get("loaded") != saved.file_id:
        try:
            data = json.load(saved)
            state.history, state.promises = data["history"], data["promises"]
            state.loaded = saved.file_id
        except (ValueError, KeyError, TypeError):
            st.error("That isn't a Next Call file.")
    backup = st.empty()

with home:
    st.info("New here? Load an example, then press **Get my next question**.")
    st.button("✨ Try an example", on_click=load_example)
    st.subheader("1. Tell me about the call")
    recording = st.audio_input("Record up to 30 seconds")
    with st.expander("Upload a file or try a sample"):
        upload = st.file_uploader("Audio file", type=["wav", "mp3", "m4a"])
        sample = os.path.exists("note.m4a") and st.checkbox("Use the sample note")
    audio = open("note.m4a", "rb") if sample else (upload or recording)

    if st.button("Turn into text", disabled=not audio):
        try:
            with st.spinner("Listening…"):
                state.note = transcribe(audio)
        except Exception as error:
            st.error(f"Couldn't hear that. Try a shorter, clearer clip. ({error})")

    with st.expander("📄 Add from a photo: invite, prescription, school notice"):
        doc = st.file_uploader("Photo or PDF", type=["png", "jpg", "jpeg", "pdf"])
        st.caption("The file is sent to Sarvam AI. Only upload what your family is happy to share.")
        if st.button("Read it into my note", disabled=not doc):
            if doc.size > 5_000_000 or state.count >= MAX_QUESTIONS:
                st.warning("File is over 5 MB, or the demo limit is reached.")
            else:
                try:
                    with st.spinner("Reading the document…"):
                        text = read_document(doc)
                    state.count += 1
                    state.note = (state.get("note", "") + " From a document: " + text).strip()
                except Exception as error:
                    st.error(f"Couldn't read it. {error}")

    st.subheader("2. Check it, then get your question")
    note = st.text_area("Fix any wrong words, or just type your note", key="note")
    if st.button("Get my next question", type="primary", disabled=not (note.strip() and person)):
        if state.count >= MAX_QUESTIONS:
            st.warning("You have reached the demo limit for this session.")
        else:
            try:
                with st.spinner("Writing your question…"):
                    info = ask(note, person, LANGUAGES[language])
                    info["code"] = LANGUAGES[language]
                    try:
                        info["soon"], info["health"] = triage(note)
                    except Exception:
                        info["soon"] = None  # the question still works without it
                state.result = info
                state.count += 1
                state.history.setdefault(person, []).append({"on": str(date.today()), "note": note})
                for promise in info.get("promises", []):
                    state.promises.append({"person": person, "text": promise, "done": False})
            except Exception as error:
                st.error(f"Something went wrong. Please try again. ({error})")

    info = state.get("result")
    if info:
        st.markdown(f'<div class="letter"><div class="stripe"></div><p>Ask {html.escape(info["person"])}</p>'
                    f'<p class="q">{html.escape(info["local"])}</p><p>{html.escape(info["question"])}</p></div>',
                    unsafe_allow_html=True)
        st.audio(info["audio"], format="audio/wav")
        if info.get("soon"):
            label = {"today": "🔴 Call today", "this_week": "🟠 Call this week", "relaxed": "🟢 No rush"}
            a, b = st.columns(2)
            a.metric("When to call", label.get(info["soon"], info["soon"]))
            b.metric("Chance health came up", f"{info['health']:.0%}")
        if st.button("✍️ Write a message to send"):
            try:
                with st.spinner("Writing…"):
                    info["message"] = draft_message(info, info["code"])
            except Exception as error:
                st.error(f"Couldn't write it. Please try again. ({error})")
        message = info.get("message")
        if message:
            st.success(message)
        spoken = st.audio_input("Or speak your own reply (under 30 seconds)", key="reply_audio")
        if st.button("Turn my reply into text", disabled=not spoken):
            try:
                with st.spinner("Tidying your words…"):
                    info["message"] = message = dictate(spoken)
            except Exception as error:
                st.error(f"Couldn't catch that. Please try again. ({error})")
        st.link_button("Send on WhatsApp", "https://wa.me/?text=" + quote(message or info["local"]))
        for i, event in enumerate(info.get("events", [])):
            try:
                st.download_button(f"Remind me: {event['what']}", calendar_file(info["person"], event),
                                   "reminder.ics", "text/calendar", key=f"cal{i}")
            except (ValueError, KeyError, TypeError):
                st.write("•", event.get("what", ""))

    with st.expander("🎬 Dub a video greeting into your family's language"):
        video = st.file_uploader("Short MP4 (under 20 MB)", type=["mp4"])
        st.caption("Only upload videos of people who agreed. The file is sent to Sarvam AI.")
        if st.button("Dub this video", disabled=not video):
            if video.size > 20_000_000 or state.count >= MAX_QUESTIONS:
                st.warning("Video is over 20 MB, or the demo limit is reached.")
            else:
                try:
                    with st.spinner("Uploading…"):
                        state.dub_job = start_dubbing(video, LANGUAGES[language])
                    state.count += 1
                except Exception as error:
                    st.error(f"Dubbing didn't start. {error}")
        if state.get("dub_job") and st.button("Check if my video is ready"):
            try:
                exports = client().dubbing.get_export_status(state.dub_job).data.exports
                ready = [e for e in exports if e.status == "completed"]
                if ready:
                    st.link_button("Download dubbed video", ready[0].download_url)
                elif any(e.status == "failed" for e in exports):
                    st.error("Dubbing failed. Try a shorter, clearer video.")
                else:
                    st.info("Still working. Check again in a minute.")
            except Exception as error:
                st.error(f"Couldn't check. {error}")

    if state.promises:
        st.subheader("Promises to keep")
        for i, p in enumerate(state.promises):
            p["done"] = st.checkbox(f"{p['text']} ({p['person']})", p["done"], key=f"p{i}")

    st.caption("Your audio and notes are sent to Sarvam AI for processing.")

with past:
    st.subheader("Set a reminder")
    who = st.text_input("Whom to call", person or "Aai", key="who")
    day = st.date_input("On which day")
    about = st.text_input("About what", "Ask how things are")
    title = f"Call {who}: {about}"
    text = f"Reminder for {day:%d %b %Y}. {title}"
    a, b, c = st.columns(3)
    a.link_button("📧 Email", f"mailto:?subject={quote(title)}&body={quote(text)}")
    b.link_button("💬 WhatsApp", "https://wa.me/?text=" + quote(text))
    c.link_button("📅 Google Calendar", "https://calendar.google.com/calendar/render?action=TEMPLATE"
                  f"&text={quote(title)}&dates={day:%Y%m%d}/{day + timedelta(days=1):%Y%m%d}")
    st.caption("Email and WhatsApp open a ready message for you to send. Calendar can alert you on the day.")
    st.subheader("Call history")
    if not state.history:
        st.write("Your calls will appear here after your first question.")
    for name, calls in state.history.items():
        with st.expander(f"{name} ({len(calls)})"):
            for call in reversed(calls):
                st.write(f"**{call['on']}**: {call['note']}")

backup.download_button("Download backup", json.dumps({"history": state.history, "promises": state.promises}),
                       "next-call-notes.json", "application/json", disabled=not state.history)
if state.get("user"):
    accounts.save(state.user, state.history, state.promises)
