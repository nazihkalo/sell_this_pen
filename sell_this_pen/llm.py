from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from datetime import datetime, UTC

from openai import APIError, APITimeoutError, OpenAI, RateLimitError


@dataclass(slots=True)
class LLMSettings:
    model: str
    temperature: float
    max_completion_tokens: int
    timeout_seconds: float
    api_max_attempts: int
    backoff_initial_seconds: float
    backoff_multiplier: float
    request_pause_seconds: float
    verbose: bool


class OpenAILLM:
    def __init__(self, settings: LLMSettings) -> None:
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is missing. Set it in your environment or .env.")

        self.settings = settings
        self.client = OpenAI(api_key=api_key, timeout=settings.timeout_seconds)
        self._request_counter = 0

    def _log(self, message: str) -> None:
        if not self.settings.verbose:
            return
        ts = datetime.now(UTC).strftime("%H:%M:%S")
        print(f"[{ts}] {message}")

    def json_completion(self, prompt: str, label: str = "request") -> tuple[dict, str]:
        last_error: Exception | None = None
        backoff = max(0.1, self.settings.backoff_initial_seconds)
        attempts = max(1, self.settings.api_max_attempts)
        self._request_counter += 1
        req_id = self._request_counter

        for attempt in range(1, attempts + 1):
            if self.settings.request_pause_seconds > 0:
                self._log(
                    f"#{req_id} {label}: sleeping {self.settings.request_pause_seconds:.2f}s before API call"
                )
                time.sleep(self.settings.request_pause_seconds)

            try:
                self._log(
                    f"#{req_id} {label}: API attempt {attempt}/{attempts} model={self.settings.model}"
                )
                kwargs: dict = dict(
                    model=self.settings.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_completion_tokens=self.settings.max_completion_tokens,
                    response_format={"type": "json_object"},
                )
                # Some models (e.g. gpt-5-mini) reject an explicit temperature parameter.
                if self.settings.temperature != 1.0:
                    kwargs["temperature"] = self.settings.temperature
                response = self.client.chat.completions.create(**kwargs)
                content = response.choices[0].message.content or "{}"
                usage = getattr(response, "usage", None)
                if usage:
                    self._log(
                        f"#{req_id} {label}: success prompt_tokens={usage.prompt_tokens} completion_tokens={usage.completion_tokens}"
                    )
                else:
                    self._log(f"#{req_id} {label}: success")
                try:
                    parsed = json.loads(content)
                except json.JSONDecodeError:
                    parsed = {}
                if not isinstance(parsed, dict):
                    parsed = {}
                return parsed, content
            except (RateLimitError, APITimeoutError, APIError) as error:
                last_error = error
                self._log(f"#{req_id} {label}: attempt {attempt} failed ({error.__class__.__name__}): {error}")
                if attempt < attempts:
                    self._log(f"#{req_id} {label}: backing off for {backoff:.2f}s")
                    time.sleep(backoff)
                    backoff *= max(1.0, self.settings.backoff_multiplier)
                continue

        raise RuntimeError(f"OpenAI request failed after {attempts} attempts: {last_error}")

