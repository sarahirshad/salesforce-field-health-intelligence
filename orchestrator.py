import sys
import os

# Ensure project root is in path
sys.path.append(os.path.abspath("."))

from src.ai.prompt_to_plan import prompt_to_plan
from src.orchestrator.plan_executor import execute_plan
from src.orchestrator.plan_normalizer import normalize_plan



def run_field_health():
    """
    Entry point for Field Health Analysis
    """
    print("\n➡️ Launching Field Health Analysis...\n")
    os.system("python src/load/run_field_health.py")


def run_prompt_ai():
    """
    Prompt-driven Salesforce setup using AI (with fallback)
    """
    print("\n🧠 Prompt-Driven Salesforce Setup (AI)\n")

    prompt = input("Enter your Salesforce instruction:\n\n> ").strip()
    if not prompt:
        print("❌ Prompt cannot be empty")
        return

    print("\n🤖 Interpreting prompt using AI...\n")

    try:
        plan = prompt_to_plan(prompt)

        print("🔍 Generated Execution Plan\n")
        for i, step in enumerate(plan.get("steps", []), start=1):
            print(f"{i}. {step}")

        confirm = input("\nProceed with this execution plan? (y/n): ").strip().lower()
        if confirm != "y":
            print("ℹ️ Execution cancelled by user")
            return

        print("\n✅ Plan confirmed")
        execute_plan(plan)

    except Exception as e:
        print(f"\n❌ AI failed to generate execution plan:\n{e}")


def main():
    """
    Main Orchestrator Menu
    """
    while True:
        print("""
=============================================
   Salesforce Prompt Orchestrator
=============================================
1️⃣  Run Field Health Analysis
2️⃣  Prompt-Driven Salesforce Setup (AI)
3️⃣  Exit
""")

        choice = input("Choose an option (1 / 2 / 3): ").strip()

        if choice == "1":
            run_field_health()

        elif choice == "2":
            run_prompt_ai()

        elif choice == "3":
            print("\n👋 Exiting Salesforce Prompt Orchestrator\n")
            break

        else:
            print("❌ Invalid choice, please try again")


if __name__ == "__main__":
    main()
