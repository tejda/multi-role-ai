from dotenv import load_dotenv
import os

load_dotenv()  # Load .env file

print("Provider:", os.getenv("LLM_PROVIDER"))
print("OpenAI key present:", bool(os.getenv("OPENAI_API_KEY")))
