"""The only file that talks to the Claude API."""
import anthropic


class LLMError(Exception):
    """The model gave no usable answer. The message is safe to show to the user."""


class Claude:
    def __init__(self, model, fallback=True, client=None):
        self.model = model
        # Reads ANTHROPIC_API_KEY, or the profile saved by `ant auth login`
        self.client = client or anthropic.Anthropic()
        self.options = {}
        if fallback:
            # If the model declines, for example on security test cases,
            # the API retries with another model
            self.options = {"fallbacks": "default", "betas": ["server-side-fallback-2026-07-01"]}
        self.input_tokens = self.output_tokens = 0

    def ask(self, messages):
        """Return (content to send back next turn, answer as text)."""
        try:
            # Streaming, because a long CSV can outlast a normal request
            with self.client.beta.messages.stream(
                model=self.model, max_tokens=64000, messages=messages, **self.options
            ) as stream:
                answer = stream.get_final_message()
        except TypeError as error:
            # The SDK raises this before sending anything if it finds no key or sign-in
            if "authentication method" not in str(error):
                raise
            raise LLMError("No API key found. Nothing was sent. Set ANTHROPIC_API_KEY in .env, "
                           "see Setup in README.md.") from error
        except anthropic.AuthenticationError as error:
            raise LLMError("The API did not accept your credentials.") from error
        except anthropic.NotFoundError as error:
            raise LLMError(f"Model {self.model!r} was not found.") from error
        except anthropic.RateLimitError as error:
            raise LLMError("Rate limit reached. Try again later.") from error
        except anthropic.APIStatusError as error:
            raise LLMError(f"API error {error.status_code}: {error.message}") from error
        except anthropic.APIConnectionError as error:
            raise LLMError("Could not reach the API. Check your connection.") from error

        self.input_tokens += answer.usage.input_tokens
        self.output_tokens += answer.usage.output_tokens
        if answer.stop_reason == "refusal":
            raise LLMError("The model declined this request. Check what the requirement contains.")
        if answer.stop_reason == "max_tokens":
            raise LLMError("The answer was cut off. Split the requirement or lower --max-cases.")
        if answer.stop_reason != "end_turn":
            raise LLMError(f"Unexpected stop reason: {answer.stop_reason}")
        return answer.content, "".join(b.text for b in answer.content if b.type == "text")
