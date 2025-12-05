import os
from openai import OpenAI
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

api_key = os.getenv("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")
mdl = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

client = OpenAI(api_key=api_key)

def call_llm(messages):
    resp = client.chat.completions.create(
        model=mdl,
        messages=messages
    )
    return resp.choices[0].message.content
