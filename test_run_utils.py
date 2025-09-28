# test_run_utils.py
from utils import (
    load_prompts,
    list_personas,
    get_prompts_for_persona,
    save_history,
    load_history,
    export_to_file,
)
import pprint

def safe_fill(prompt):
    # simple placeholder replacements for our starter prompts
    return (prompt
            .replace("{{manager}}", "Alice")
            .replace("{{topic}}", "Q3 Roadmap")
            .replace("{{industry}}", "retail")
            .replace("{{role}}", "Backend Engineer")
            .replace("{{years}}", "5")
            .replace("{{skills}}", "Java, Spring")
            .replace("{{product_faq}}", "Product FAQ doc"))

def main():
    print("Loading prompts.json ...")
    prompts = load_prompts()
    print(f"Loaded {len(prompts)} prompts.\n")

    personas = list_personas(prompts)
    print("Personas found:")
    pprint.pprint(personas)
    print()

    chosen_persona = personas[0]
    print("Testing persona:", chosen_persona)
    persona_prompts = get_prompts_for_persona(prompts, chosen_persona)
    for p in persona_prompts:
        print(f"- {p['id']} | {p['title']}")
        print("  prompt:", p["prompt"])
    print()

    # pick first prompt for this persona
    sample = persona_prompts[0]
    filled = safe_fill(sample["prompt"])
    print("Filled prompt to send:")
    print(filled)
    print()

    # simulate AI response (we're not calling any API yet)
    fake_response = "TEST: This is a simulated AI response for testing utilities."

    # save to history
    save_history(chosen_persona, sample["title"], filled, fake_response)
    print("Saved a history entry.\n")

    # load recent history and print
    rows = load_history(limit=5)
    print("Recent history rows (most recent first):")
    for row in rows:
        # row = (persona, title, prompt, response, timestamp)
        print("---")
        print("Persona:", row[0])
        print("Title:  ", row[1])
        print("Prompt:  ", row[2])
        print("Response:", row[3])
        print("Time:   ", row[4])
    print()

    # export to markdown
    outpath = export_to_file(chosen_persona, sample["title"], filled, fake_response)
    print("Exported md to:", outpath)
    print("\nTEST COMPLETE.")

if __name__ == "__main__":
    main()
