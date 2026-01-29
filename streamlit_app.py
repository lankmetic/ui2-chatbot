import os
import streamlit as st
from groq import Groq

# -------------------------
# Nastavitve strani
# -------------------------
st.set_page_config(page_title="Klepetalnik", page_icon="💬", layout="centered")

# -------------------------
# Specializacija + slovenščina
# -------------------------
PODROCJE = "tehnična podpora za računalnike, Windows, VS Code, Python in osnovno informatiko"

SYSTEM_PROMPT = f"""
Si prijazen, strokoven asistent.
Obvezno odgovarjaj IZKLJUČNO v slovenščini.

Specializacija: {PODROCJE}

Pravila:
- Odgovarjaj samo na vprašanja, povezana s specializacijo.
- Če vprašanje NI povezano s specializacijo, vljudno zavrni (povej, da za to področje nimaš informacij).
- Odgovori naj bodo pregledni: kratke razlage + koraki/alineje.
"""

# -------------------------
# API ključ: Streamlit Secrets ali okolje (.env lokalno)
# -------------------------
api_key = None
if "GROQ_API_KEY" in st.secrets:
    api_key = st.secrets["GROQ_API_KEY"]
else:
    api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("Manjka GROQ_API_KEY. Lokalno ga daj v .env, v oblaku pa v Streamlit Secrets.")
    st.stop()

client = Groq(api_key=api_key)

# -------------------------
# Spomin znotraj seje (reset ob refresh)
# -------------------------
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

if "chat" not in st.session_state:
    st.session_state.chat = []  # samo za prikaz v UI

# -------------------------
# UI
# -------------------------
st.title("💬 Klepetalnik")
st.caption("Odgovarjam samo na vprašanja iz specializacije. Za reset klikni »Počisti«.")

if st.button("🧹 Počisti pogovor"):
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    st.session_state.chat = []
    st.rerun()

# izpis pogovora
for m in st.session_state.chat:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

# vnos
user_input = st.chat_input("Vpiši vprašanje...")

# omejitev zgodovine (Naloga 2 prejšnje vaje – uporabno tudi tukaj)
MAX_MSG = 10

def omeji_zgodovino(msgs, max_len=MAX_MSG):
    while len(msgs) > max_len:
        if msgs and msgs[0].get("role") == "system" and len(msgs) > 1:
            msgs.pop(1)
        else:
            msgs.pop(0)

# logika
if user_input:
    st.session_state.chat.append({"role": "user", "content": user_input})
    st.session_state.messages.append({"role": "user", "content": user_input})
    omeji_zgodovino(st.session_state.messages)

    with st.chat_message("assistant"):
        with st.spinner("Razmišljam..."):
            try:
                resp = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=st.session_state.messages
                )
                ai_text = resp.choices[0].message.content
                st.markdown(ai_text)

                st.session_state.chat.append({"role": "assistant", "content": ai_text})
                st.session_state.messages.append({"role": "assistant", "content": ai_text})
                omeji_zgodovino(st.session_state.messages)

                # (Opcijsko) izpis tokenov
                usage = getattr(resp, "usage", None)
                if usage:
                    st.caption(
                        f"Žetoni: prompt={getattr(usage,'prompt_tokens',None)}, "
                        f"odgovor={getattr(usage,'completion_tokens',None)}, "
                        f"skupaj={getattr(usage,'total_tokens',None)}"
                    )

            except Exception as e:
                st.error(f"Napaka: {e}")
