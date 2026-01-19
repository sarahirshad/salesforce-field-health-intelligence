import sys
import os

sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
)
from src.ai.intent_parser import parse_intent

while True:
    user_input = input("\n🤖 Ask Salesforce Copilot: ")

    if user_input.lower() in ["exit", "quit"]:
        break

    intent = parse_intent(user_input)
    print("\n🧠 AI Intent:\n", intent)
