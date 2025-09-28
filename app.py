import streamlit as st
from utils import (
    load_prompts,
    list_personas,
    get_prompts_for_persona,
    save_history,
    export_to_file,
    load_history,   # ✅ make sure this exists in utils.py
)
from ai_client import get_provider
import sqlite3   ### NEW ###

def fill_placeholders(prompt: str) -> str:
    """Replace {{placeholders}} interactively using Streamlit inputs."""
    import re
    final = prompt
    placeholders = re.findall(r"\{\{(.*?)\}\}", prompt)
    for ph in placeholders:
        val = st.text_input(f"Enter value for {ph}", "")
        if val:
            final = final.replace(f"{{{{{ph}}}}}", val)
    return final

def refine_prompt(provider, prompt):
    """Use AI to improve a prompt before execution."""
    wrapper = f"Make this a power prompt: {prompt}\nReturn only the improved prompt."
    result = provider.generate(wrapper, temperature=0.0)
    return result.get("text", str(result)) if isinstance(result, dict) else result

### NEW ###
def show_cost_report():
    st.header("📊 Cost Report")

    conn = sqlite3.connect("history.db")
    cur = conn.cursor()
    cur.execute("""
        SELECT id, persona, title, cost_usd, total_tokens, timestamp
        FROM history ORDER BY id DESC LIMIT 20
    """)
    rows = cur.fetchall()

    if not rows:
        st.info("No history yet. Run some prompts first!")
        return

    # Show table
    st.subheader("Recent Queries")
    st.table(rows)

    # Totals
    cur.execute("SELECT COUNT(*), SUM(cost_usd) FROM history")
    count, total_cost = cur.fetchone()
    avg = (total_cost / count) if count else 0

    st.subheader("Summary")
    st.write(f"**Total queries:** {count}")
    st.write(f"**Total cost:** ${total_cost:.6f}")
    st.write(f"**Average cost per query:** ${avg:.6f}")

    conn.close()

def main():
    st.title("🤖 Multi-Role AI Persona Assistant")

    # Tabs: Assistant + Cost Report
    tab1, tab2 = st.tabs(["🧑‍💻 Assistant", "📊 Cost Report"])  ### NEW ###

    with tab1:
        # Load prompts and provider
        prompts = load_prompts()
        provider = get_provider()

        # Persona selection
        personas = list_personas(prompts)
        persona = st.selectbox("Select a persona", personas)

        # Task selection
        persona_prompts = get_prompts_for_persona(prompts, persona)
        titles = [p["title"] for p in persona_prompts]
        title = st.selectbox("Select a task", titles)

        # Get selected prompt object
        prompt_obj = next(p for p in persona_prompts if p["title"] == title)

        # Fill placeholders
        final_prompt = fill_placeholders(prompt_obj["prompt"])

        # Manual editing
        final_prompt = st.text_area("Prompt (you can edit before sending)", value=final_prompt, height=150)

        # Refinement option
        if st.checkbox("Refine prompt with AI before sending"):
            refined = refine_prompt(provider, final_prompt)
            st.subheader("Refined Prompt")
            st.write(refined)
            if st.button("Use Refined Prompt"):
                final_prompt = refined

        # Run button
        if st.button("Send Prompt"):
            with st.spinner("Sending prompt to OpenAI..."):
                result = provider.generate(final_prompt)

            st.subheader("AI Response")
            st.write(result["text"])

            # Cost info
            st.info(f"Tokens: {result['total_tokens']} "
                    f"(Prompt {result['prompt_tokens']}, Completion {result['completion_tokens']})\n"
                    f"Estimated cost: ${result['cost_usd']:.6f}")

            # Save to history
            save_history(persona, title, final_prompt, result)
            st.success("Saved to history.db ✅")

            # Export option
            if st.button("Export Response to File"):
                path = export_to_file(persona, title, final_prompt, result["text"])
                st.success(f"Exported to {path}")

    with tab2:   ### NEW ###
        show_cost_report()


if __name__ == "__main__":
    main()
