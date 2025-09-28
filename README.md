# 🤖 Multi-Role AI Persona Assistant

A Python + Streamlit project that turns the *Gemini Prompting Guide* into a **working AI assistant**.  
Pick a persona (Executive, HR, Marketing, etc.), select a task, refine prompts, and get structured AI outputs — with history + cost tracking included.

---

## ✨ Features
- 🎭 **Role-based prompt library** (`prompts.json`)  
- 🧩 **Interactive workflow** → choose, edit, refine, run  
- ⚡ **Refinement loop** → turn normal prompts into *power prompts*  
- 💾 **History & export** → saves queries + responses (SQLite + Markdown)  
- 💰 **Cost tracking** → tokens + estimated spend per enquiry  
- 🌐 **Streamlit Web UI** + 🖥 **CLI assistant**  

---

## 🚀 Quick Start

```bash
# Clone repo
git clone https://github.com/yourusername/multi-role-ai.git
cd multi-role-ai

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate   # Windows
source .venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Add your API key
cp .env.example .env
# edit .env with your OPENAI_API_KEY
