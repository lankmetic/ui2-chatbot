import os
from datetime import datetime
from groq import Groq
from dotenv import load_dotenv

MAX_MSG = 10
LOG_FILE = "zgodovina_pogovora.txt"

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

messages = [
    {"role": "system", "content": "Si prijazen asistent, strokovnjak za informatiko."}
]

print("--- Klepetalnik je pripravljen! (vpiši 'stop' za izhod) ---")


def omeji_zgodovino(msgs, max_len=MAX_MSG):
    """Omeji zgodovino na max_len, pri tem poskusi ohraniti system sporočilo."""
    while len(msgs) > max_len:
        if msgs and msgs[0].get("role") == "system" and len(msgs) > 1:
            msgs.pop(1)
        else:
            msgs.pop(0)


def shrani_pogovor_v_datoteko(msgs, filename=LOG_FILE):
    """Shrani celoten pogovor v datoteko (append) z datumom/uro."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(filename, "a", encoding="utf-8") as f:
        f.write(f"\n===== Pogovor shranjen: {timestamp} =====\n")
        for m in msgs:
            role = m.get("role", "unknown")
            content = m.get("content", "")
            f.write(f"{role.upper()}: {content}\n")
        f.write("===== KONEC POGOVORA =====\n")


while True:
    vnos = input("Vi: ")
    if vnos.lower() == "stop":
        try:
            shrani_pogovor_v_datoteko(messages)
            print(f"\nPogovor shranjen v datoteko: {LOG_FILE}\n")
        except Exception as e:
            print(f"Prišlo je do napake pri shranjevanju: {e}")
        break

    messages.append({"role": "user", "content": vnos})
    omeji_zgodovino(messages)

    try:
        odgovor = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages
        )

        ai_text = odgovor.choices[0].message.content
        print(f"\nAI: {ai_text}\n")

        usage = getattr(odgovor, "usage", None)
        if usage:
            print("Poraba žetonov:")
            print(f" - vprašanje (prompt_tokens): {usage.prompt_tokens}")
            print(f" - odgovor (completion_tokens): {usage.completion_tokens}")
            print(f" - skupaj (total_tokens): {usage.total_tokens}\n")
        else:
            print("Poraba žetonov: ni podatka (usage ni prisoten v odgovoru)\n")

        messages.append({"role": "assistant", "content": ai_text})
        omeji_zgodovino(messages)

    except Exception as e:
        print(f"Prišlo je do napake: {e}")
