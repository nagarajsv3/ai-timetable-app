import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_timetable_llm(teachers, subjects, slots):
    prompt = f"""
You are a college scheduling assistant.
RULES:
- No teacher clash
- One subject per time slot
- Teachers and subjects given

Teachers: {teachers}
Subjects: {subjects}
Slots: {slots}

OUTPUT JSON ONLY:
[
  {{
    "slot": "<slot>",
    "subject": "<subject>",
    "teacher": "<teacher>"
  }}
]
"""
    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )
    text = response.choices[0].message.content
    return json.loads(text)
