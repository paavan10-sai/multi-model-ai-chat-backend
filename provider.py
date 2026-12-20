"""Provider selection and normalized LLM responses. No network call occurs at import time."""
from dataclasses import dataclass
import os

class ConfigurationError(RuntimeError):
    pass

class UnknownProviderError(ValueError):
    pass

@dataclass
class NormalizedResult:
    text: str
    provider: str
    status: str = "ok"

class BaseProvider:
    name = "base"
    def __init__(self, api_key=None, model=None):
        self.api_key = api_key
        self.model = model
    def validate_config(self):
        if not self.api_key:
            raise ConfigurationError(
                f"{self.name} API key is missing. Set the required environment variable before sending a request."
            )
    def generate(self, prompt):
        raise NotImplementedError

class OpenAIProvider(BaseProvider):
    name = "openai"
    key_name = "OPENAI_API_KEY"
    def __init__(self, api_key=None, model=None):
        super().__init__(api_key if api_key is not None else os.getenv(self.key_name),
                         model or os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
    def generate(self, prompt):
        self.validate_config()  # Validate locally before importing/calling the SDK.
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError("OpenAI SDK is not installed. Run: pip install -r requirements.txt") from exc
        response = OpenAI(api_key=self.api_key).chat.completions.create(
            model=self.model, messages=[{"role": "user", "content": prompt}]
        )
        content = response.choices[0].message.content or ""
        return NormalizedResult(content.strip(), self.name)

class GeminiProvider(BaseProvider):
    name = "gemini"
    key_name = "GEMINI_API_KEY"
    def __init__(self, api_key=None, model=None):
        super().__init__(api_key if api_key is not None else os.getenv(self.key_name),
                         model or os.getenv("GEMINI_MODEL", "gemini-2.0-flash"))
    def generate(self, prompt):
        self.validate_config()
        try:
            from google import genai
        except ImportError as exc:
            raise RuntimeError("Google Gen AI SDK is not installed. Run: pip install -r requirements.txt") from exc
        client = genai.Client(api_key=self.api_key)
        response = client.models.generate_content(model=self.model, contents=prompt)
        return NormalizedResult((getattr(response, "text", None) or "").strip(), self.name)

class MockProvider(BaseProvider):
    name = "mock"
    def __init__(self, response="Mock response"):
        super().__init__(api_key="mock-key")
        self.response = response
    def generate(self, prompt):
        return NormalizedResult(self.response.strip(), self.name)

def get_provider(name):
    """Return only an explicitly supported provider; never silently fall back."""
    normalized = (name or "").strip().lower()
    providers = {"openai": OpenAIProvider, "gemini": GeminiProvider, "mock": MockProvider}
    if normalized not in providers:
        raise UnknownProviderError(
            f"Unknown provider '{name}'. Choose one of: openai, gemini, mock."
        )
    return providers[normalized]()
