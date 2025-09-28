from ai_client import get_provider

def main():
    provider = get_provider()
    prompt = "Write a short haiku about a software engineer learning AI."
    response = provider.generate(prompt)
    print("\n--- AI Response ---")
    print(response)

if __name__ == "__main__":
    main()
