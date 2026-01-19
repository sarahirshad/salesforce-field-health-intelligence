# src/ai/intent_parser.py

import os
import json
from groq import Groq
from src.ai.system_prompt import SYSTEM_PROMPT


client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def parse_intent(user_input: str) -> dict:
    """
    Uses GROQ to convert user prompt into structured task JSON
    """

    response = client.chat.completions.create(
        model="llama3-70b-8192",
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_input}
        ]
    )

    content = response.choices[0].message.content

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {
            "tasks": [
                {
                    "name": "clarify",
                    "message": "AI returned invalid response"
                }
            ]
        }
