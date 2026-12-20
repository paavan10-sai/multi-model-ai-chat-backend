"""Interactive command-line chat. Type /exit to quit."""
from provider import get_provider, ConfigurationError, UnknownProviderError

def run_chat():
    print("Multi-model AI Chat Backend")
    print("Providers: openai, gemini, mock")
    name = input("Select provider: ").strip()
    try:
        provider = get_provider(name)
    except UnknownProviderError as exc:
        print(f"Error: {exc}")
        return
    print("Type /exit to quit.")
    while True:
        try:
            prompt = input("You: ").strip()
            if prompt.lower() in {"/exit", "exit", "quit"}:
                print("Goodbye!")
                return
            if not prompt:
                print("Assistant: Please enter a non-empty message.")
                continue
            result = provider.generate(prompt)
            print(f"Assistant: {result.text if result.text else '(No text response)'}")
        except (ConfigurationError, RuntimeError) as exc:
            print(f"Local/API error: {exc}")
        except (EOFError, KeyboardInterrupt):
            print("\\nGoodbye!")
            return

if __name__ == "__main__":
    run_chat()
