from dotenv import load_dotenv
import os
from groq import Groq

# naloži spremenljivke iz .env
load_dotenv()

# ustvari klienta
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# pošlji testno vprašanje
response = client.chat.completions.create(
    model="llama3-8b-8192",
    messages=[
        {"role": "user", "content": "Pozdravljen! Ali deluješ?"}
    ]
)

print(response.choices[0].message.content)
