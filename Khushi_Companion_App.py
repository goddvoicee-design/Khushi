"""
Khushi Companion — Tribute & Memory Assistant
Single-file Streamlit app you can run locally to: 
- Save memories, photos (paths), dates and short captions about Khushi
- View a timeline / memory wall
- Generate poems (including 18-line poem) and letters based on your saved memories
- Create downloadable voice notes (TTS) of generated texts

IMPORTANT: This app is a *tribute / memory tool* for your personal use. It does NOT impersonate Khushi or claim to be her. Use responsibly.

Run: pip install streamlit pyttsx3
Then: streamlit run Khushi_Companion_App.py

Files created: ./khushi_data.json and ./audio/ for generated voice notes
"""

import streamlit as st
from pathlib import Path
import json
from datetime import datetime
import pyttsx3
import uuid

DATA_FILE = Path("khushi_data.json")
AUDIO_DIR = Path("audio")
AUDIO_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="Khushi Companion — Tribute", layout="wide")

# ---------------------------
# Utilities: load/save DB
# ---------------------------

def load_db():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text())
        except Exception:
            return {"memories": []}
    return {"memories": []}


def save_db(db):
    DATA_FILE.write_text(json.dumps(db, indent=2, default=str))


# ---------------------------
# Memory model
# ---------------------------

def add_memory(db, title, text, date_str, tags, photo_path):
    mem = {
        "id": str(uuid.uuid4()),
        "title": title,
        "text": text,
        "date": date_str,
        "tags": tags,
        "photo": photo_path,
        "created_at": datetime.now().isoformat()
    }
    db["memories"].append(mem)
    save_db(db)
    return mem


# ---------------------------
# Simple generators
# ---------------------------

def generate_18_line_poem(name, memories):
    # Compose 18 lines by mixing templates and memory snippets
    lines = []
    templates = [
        "Tonight I count moments — each one begins with {name}",
        "You laugh and the small world inside me becomes bright",
        "I keep the map of your smile in the pocket of my wonky days",
        "There are songs that steal my breath; yours keeps it safe",
        "Distance sharpens the edges of how I miss you",
        "I learned the language of your silences and praised it",
        "Your name is the shortest prayer I never speak aloud",
        "I paint ordinary mornings in your colours",
        "You wear patience like a crown; I wear your name like luck",
        "I would trade a thousand sunsets for one sunrise beside you",
        "Our jokes live longer than the boxes they were made in",
        "I collect little proofs of you — a receipt, a laugh, a text",
        "If I could fold time, I’d press us into the smallest safe place",
        "You are the surprise at the end of my careful plans",
        "I keep thinking of your hands and how they fix my storms",
        "Today, on the 18th, I promise to remember this like a holy thing",
        "May every wish you whisper be louder than all the rest",
        "And if the world forgets to be kind, I will not"
    ]

    # Insert memory snippets if available
    mem_texts = [m["text"] for m in memories if m.get("text")]
    i = 0
    for t in templates:
        if i < len(mem_texts):
            snippet = mem_texts[i].split('.')[:1][0].strip()
            line = t.format(name=name) + (": " + snippet if snippet else "")
            i += 1
        else:
            line = t.format(name=name)
        lines.append(line)
        if len(lines) >= 18:
            break
    return lines[:18]


def generate_letter(name, memories):
    # Build a short, heartfelt letter using memory hooks
    open_line = f"Khushi,\n\nSome stories arrive fully formed. Ours kept adding small, impossible details."
    body = []
    if memories:
        sorted_m = sorted(memories, key=lambda x: x.get("date") or x.get("created_at"))
        for m in sorted_m[:4]:
            body.append(f"I remember {m.get('title','a day we shared')} — {m.get('text')[:120]}")
    else:
        body.append("I remember how simply being with you felt like coming home.")

    close = "\n\nHappy Birthday. From faraway today, I am closer than you think.\n\n— Always yours"
    return open_line + "\n\n" + "\n\n".join(body) + close


# ---------------------------
# TTS
# ---------------------------

def tts_save(text, filename):
    # Uses pyttsx3 to save a wav file locally
    engine = pyttsx3.init()
    path = AUDIO_DIR / filename
    engine.save_to_file(text, str(path))
    engine.runAndWait()
    return path


# ---------------------------
# App layout
# ---------------------------

st.title("Khushi Companion — Tribute & Memory Assistant")
st.markdown("Use this app to collect memories, craft poems & letters, and create voice notes you can keep or send privately.")

db = load_db()

col1, col2 = st.columns([2,1])

with col1:
    st.header("Add a new memory")
    with st.form("mem_form"):
        t = st.text_input("Title (e.g., 'Boat ride in Kolkata')")
        d = st.date_input("Date of memory (or when it happened)", value=datetime.today())
        txt = st.text_area("Short description / memory text", help="Write a single short paragraph that captures the memory")
        tags = st.text_input("Tags (comma-separated)")
        photo = st.text_input("Photo path or URL (optional)")
        submitted = st.form_submit_button("Save memory")
        if submitted:
            mem = add_memory(db, t or f"Memory {len(db['memories'])+1}", txt, d.isoformat(), [x.strip() for x in tags.split(',') if x.strip()], photo)
            st.success("Saved memory — you can view it in the Timeline below.")

    st.markdown("---")
    st.header("Timeline / Memory Wall")
    if db.get("memories"):
        for m in sorted(db["memories"], key=lambda x: x.get("date") or x.get("created_at"), reverse=True):
            st.subheader(m.get("title"))
            st.caption(m.get("date"))
            st.write(m.get("text"))
            if m.get("photo"):
                st.text("Photo: " + m.get("photo"))
            st.markdown("---")
    else:
        st.info("No memories yet. Add the small things — they grow into a whole story.")

with col2:
    st.header("Create & Generate")
    name = st.text_input("Name to use in poems/letters", value="Khushi")

    if st.button("Generate 18-line poem"):
        poem_lines = generate_18_line_poem(name, db.get("memories", []))
        st.write("\n".join([f"{i+1}. {l}" for i,l in enumerate(poem_lines)]))
        st.download_button("Download poem as .txt", data='\n'.join(poem_lines), file_name="18_line_poem.txt")

    if st.button("Generate Letter (short)"):
        letter = generate_letter(name, db.get("memories", []))
        st.text_area("Letter", value=letter, height=300)
        st.download_button("Download letter (.txt)", data=letter, file_name="khushi_letter.txt")

    st.markdown("---")
    st.subheader("Make a Voice Note (TTS)")
    voice_text = st.text_area("Text to speak (use generated poem/letter or write your own)", height=150)
    vn_name = st.text_input("Output filename (without extension)", value=f"voice_note_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    if st.button("Create voice note (save wav)"):
        if not voice_text.strip():
            st.error("Add some text first.")
        else:
            out_path = tts_save(voice_text, vn_name + ".wav")
            st.success(f"Saved voice note to {out_path}")
            with open(out_path, 'rb') as f:
                st.download_button("Download voice note (.wav)", data=f, file_name=out_path.name)

    st.markdown("---")
    st.header("Surprise & Plan")
    st.write("This section helps you prepare surprise plans you can execute remotely (no automatic sending is performed). Use these templates to copy into WhatsApp / Instagram messages manually.")
    surprise = st.selectbox("Choose a template", ["Midnight Poem Drop (18 lines)", "Virtual Movie Date Plan", "Countdown Messages (daily)", "Treasure Hunt (WhatsApp clues)"])
    if st.button("Create plan details"):
        if surprise == "Midnight Poem Drop (18 lines)":
            poem = generate_18_line_poem(name, db.get('memories', []))
            st.write("Send these 18 lines, one per minute starting at 00:00. Copy and paste into your sending tool:")
            st.code('\n'.join(poem))
        elif surprise == "Virtual Movie Date Plan":
            st.write("Plan: Sync a movie, get snacks delivered to her (send UPI or gift card), and call while watching. Steps:")
            st.write("1) Pick a movie both love\n2) Send a sweet message with a link to a meetup time\n3) Send snacks money or gift card privately\n4) Start the stream together and voice/video call")
        elif surprise == "Countdown Messages (daily)":
            st.write("Write short messages for the next X days. Use these headings and fill them with personal lines:")
            st.write("\n".join([f'Day {i+1}: Reason I love you — ' for i in range(10)]))
        else:
            st.write("Treasure Hunt template: Create 6 clues tied to memories. Each clue leads to the next clue sent via WhatsApp. Final clue reveals a video message link stored in Google Drive (private).")

st.sidebar.header("Quick actions")
if st.sidebar.button("Export all memories (.json)"):
    st.sidebar.download_button("Download DB", data=json.dumps(db, indent=2), file_name="khushi_data_export.json")

st.sidebar.markdown("---")
st.sidebar.write("Tip: Do not store very sensitive personal information here. This tool is meant for your private use and keeps data locally.")

# End of app
