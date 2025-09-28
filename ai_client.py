import os
from dotenv import load_dotenv
from openai import OpenAI

# Load .env file
load_dotenv()

class OpenAIProvider:
    def __init__(self, model="gpt-4o-mini"):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("❌ OPENAI_API_KEY not set in .env file")
        self.client = OpenAI(api_key=self.api_key)
        self.model = model

        # Pricing (per 1K tokens, in USD) — adjust if you change models
        self.input_rate = 0.00015    # cost per 1K prompt tokens
        self.output_rate = 0.00060   # cost per 1K completion tokens

    def generate(self, prompt, temperature=0.3, max_tokens=500):
        """Send a prompt to OpenAI and return response, usage, and cost."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
            )

            # Extract text
            text = response.choices[0].message.content.strip()

            # Extract usage
            usage = response.usage
            prompt_tokens = usage.prompt_tokens
            completion_tokens = usage.completion_tokens
            total_tokens = usage.total_tokens

            # Calculate cost
            prompt_cost = (prompt_tokens / 1000) * self.input_rate
            completion_cost = (completion_tokens / 1000) * self.output_rate
            total_cost = prompt_cost + completion_cost

            return {
                "text": text,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": total_tokens,
                "cost_usd": total_cost,
            }

        except Exception as e:
            return {"text": f"❌ Error: {e}"}


def get_provider():
    """Return the active LLM provider (currently OpenAI only)."""
    provider_name = os.getenv("LLM_PROVIDER", "openai").lower()
    if provider_name == "openai":
        return OpenAIProvider()
    else:
        raise RuntimeError(f"Unsupported provider: {provider_name}")
