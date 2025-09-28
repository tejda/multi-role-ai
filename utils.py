import json
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = "history.db"


# ---------- PROMPT LOADING ----------
def load_prompts(path="prompts.json"):
    """Load prompts from a JSON file."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def list_personas(prompts):
    """Return a sorted list of unique persona names."""
    return sorted({p["persona"] for p in prompts})


def get_prompts_for_persona(prompts, persona):
    """Return all prompts belonging to a persona."""
    return [p for p in prompts if p["persona"] == persona]


# ---------- CLI HELPER ----------
def choose(options, label="Choose an option"):
    """Simple CLI menu for picking an option from a list."""
    print(f"\n{label}:")
    for i, opt in enumerate(options, start=1):
        print(f"{i}. {opt}")
    while True:
        try:
            idx = int(input("Enter number: ")) - 1
            if 0 <= idx < len(options):
                return options[idx]
        except ValueError:
            pass
        print("Invalid choice, try again.")


# ---------- HISTORY (SQLite) ----------
def ensure_db():
    """Ensure history database exists with the right table."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            persona TEXT,
            title TEXT,
            prompt TEXT,
            response TEXT,
            prompt_tokens INTEGER,
            completion_tokens INTEGER,
            total_tokens INTEGER,
            cost_usd REAL,
            timestamp TEXT
        )
    """)
    conn.commit()
    return conn



def save_history(persona, title, prompt, response_obj):
    """Save a prompt-response pair with cost and token usage into SQLite."""
    conn = ensure_db()
    conn.execute(
        """INSERT INTO history (
            persona, title, prompt, response,
            prompt_tokens, completion_tokens, total_tokens, cost_usd, timestamp
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            persona,
            title,
            prompt,
            response_obj["text"],
            response_obj.get("prompt_tokens", 0),
            response_obj.get("completion_tokens", 0),
            response_obj.get("total_tokens", 0),
            response_obj.get("cost_usd", 0.0),
            datetime.utcnow().isoformat(),
        ),
    )
    conn.commit()
    conn.close()



def load_history(limit=10):
    """Retrieve the most recent prompt-response history entries."""
    conn = ensure_db()
    cur = conn.cursor()
    cur.execute("SELECT persona, title, prompt, response, timestamp FROM history ORDER BY id DESC LIMIT ?", (limit,))
    rows = cur.fetchall()
    conn.close()
    return rows


# ---------- EXPORT ----------
def export_to_file(persona, title, prompt, response, folder="data/exported"):
    """Save AI output to a Markdown file."""
    Path(folder).mkdir(parents=True, exist_ok=True)
    filename = Path(folder) / f"{persona}_{int(datetime.now().timestamp())}.md"
    content = f"# Persona: {persona}\n\n## Title\n{title}\n\n## Prompt\n{prompt}\n\n## Response\n{response}\n"
    filename.write_text(content, encoding="utf-8")
    return str(filename)
