from utils import (
    load_prompts,
    list_personas,
    get_prompts_for_persona,
    choose,
    save_history,
    export_to_file,
)
from ai_client import get_provider

def fill_placeholders(prompt):
    """Ask user to fill in placeholders like {{role}}, {{manager}}, etc."""
    final = prompt
    import re
    placeholders = re.findall(r"\{\{(.*?)\}\}", prompt)
    for ph in placeholders:
        val = input(f"Enter value for {ph}: ")
        final = final.replace(f"{{{{{ph}}}}}", val)
    return final


def refine_prompt(provider, prompt):
    """Use AI to improve a prompt before execution."""
    wrapper = f"Make this a power prompt: {prompt}\nReturn only the improved prompt."
    result = provider.generate(wrapper, temperature=0.0)
    return result.get("text", str(result)) if isinstance(result, dict) else result


def main():
    # Load prompts
    prompts = load_prompts()
    provider = get_provider()

    print("🤖 Multi-Role AI Persona Assistant")
    print("=" * 40)

    # Step 1: Choose persona
    personas = list_personas(prompts)
    persona = choose(personas, "Select a persona")

    # Step 2: Choose prompt
    persona_prompts = get_prompts_for_persona(prompts, persona)
    titles = [p["title"] for p in persona_prompts]
    title = choose(titles, f"Select a task for {persona}")
    prompt_obj = next(p for p in persona_prompts if p["title"] == title)

    # Step 3: Fill placeholders
    final_prompt = fill_placeholders(prompt_obj["prompt"])

    # Step 4: Allow editing
    edit = input("\nDo you want to edit this prompt before sending? (y/n): ").lower()
    if edit == "y":
        final_prompt = input("Enter your custom prompt: ")

    # Step 5: Offer refinement
    refine = input("\nDo you want AI to refine this into a power prompt? (y/n): ").lower()
    if refine == "y":
        refined = refine_prompt(provider, final_prompt)
        print("\n--- Refined Prompt ---")
        print(refined)
        use_refined = input("\nUse refined prompt instead? (y/n): ").lower()
        if use_refined == "y":
            final_prompt = refined

    # Step 6: Send to OpenAI
    print("\n>>> Sending prompt to OpenAI...")
    result = provider.generate(final_prompt)

    # Step 7: Show response
    if isinstance(result, dict):
        print("\n--- AI Response ---")
        print(result["text"])
        print("-" * 40)
        print(f"Tokens used: {result['total_tokens']} "
              f"(Prompt: {result['prompt_tokens']}, Completion: {result['completion_tokens']})")
        print(f"Estimated cost: ${result['cost_usd']:.6f} USD")
    else:
        print("\n--- AI Response ---")
        print(result)
        print("-" * 40)

    # Step 8: Save to history (store dict if available)
    save_history(persona, title, final_prompt, result)
    print("✅ Saved to history.db")

    # Step 9: Export option
    exp = input("Do you want to export this response to a file? (y/n): ").lower()
    if exp == "y":
        if isinstance(result, dict):
            text_to_export = result["text"]
        else:
            text_to_export = str(result)
        path = export_to_file(persona, title, final_prompt, text_to_export)
        print(f"✅ Exported to {path}")


if __name__ == "__main__":
    main()
