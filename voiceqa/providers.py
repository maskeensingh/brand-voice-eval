"""Pluggable inference provider abstraction.

Supports local MLX (Apple Silicon), Ollama HTTP, OpenAI-compatible endpoints,
and a deterministic rule-based provider for offline unit tests and fast linting.
Only one local 7B model is kept resident at a time.
"""

from __future__ import annotations

import os
import re
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

import httpx


@dataclass
class GenerationResult:
    text: str
    model: str
    provider: str
    seconds: float
    prompt_tokens: int
    output_tokens: int
    truncated: bool
    temperature: float
    seed: int | None = None
    adapter: str | None = None

    def to_meta(self) -> dict[str, Any]:
        return {
            "model": self.model,
            "provider": self.provider,
            "seconds": round(self.seconds, 4),
            "prompt_tokens": self.prompt_tokens,
            "output_tokens": self.output_tokens,
            "truncated": self.truncated,
            "temperature": self.temperature,
            "seed": self.seed,
            "adapter": self.adapter,
        }


class InferenceProvider(ABC):
    name: str
    model_id: str

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system: str | None = None,
        max_tokens: int = 256,
        temperature: float = 0.0,
        seed: int = 42,
    ) -> GenerationResult:
        raise NotImplementedError

    def close(self) -> None:
        return None


class MLXProvider(InferenceProvider):
    """Apple Silicon local inference using mlx-lm."""

    def __init__(
        self,
        model_id: str = "mlx-community/Qwen2.5-7B-Instruct-4bit",
        revision: str | None = "c26a38f6a37d0a51b4e9a1eb3026530fa35d9fed",
        adapter_path: str | None = None,
        max_context: int = 2048,
    ) -> None:
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        import mlx.core as mx
        from mlx_lm import load

        self._mx = mx
        self.name = "mlx"
        self.model_id = model_id
        self.revision = revision
        self.adapter_path = adapter_path
        self.max_context = max_context
        self.model, self.tok = load(
            model_id,
            revision=revision,
            adapter_path=adapter_path,
        )
        self.model.eval()

    def generate(
        self,
        prompt: str,
        system: str | None = None,
        max_tokens: int = 256,
        temperature: float = 0.0,
        seed: int = 42,
    ) -> GenerationResult:
        from mlx_lm import stream_generate
        from mlx_lm.sample_utils import make_sampler

        mx = self._mx
        mx.random.seed(seed)
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        rendered = self.tok.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        prompt_tokens = len(self.tok.encode(rendered))
        limit = min(max_tokens, self.max_context - prompt_tokens)
        if limit < 32:
            raise ValueError(
                f"Prompt ({prompt_tokens} tokens) leaves insufficient context ({self.max_context})."
            )
        start = time.monotonic()
        chunks: list[str] = []
        last = None
        for item in stream_generate(
            self.model,
            self.tok,
            prompt=rendered,
            max_tokens=limit,
            sampler=make_sampler(temp=temperature),
        ):
            chunks.append(item.text)
            last = item
        elapsed = time.monotonic() - start
        gen_tokens = last.generation_tokens if last is not None else 0
        text = "".join(chunks).strip()
        mx.clear_cache()
        return GenerationResult(
            text=text,
            model=self.model_id,
            provider=self.name,
            seconds=elapsed,
            prompt_tokens=prompt_tokens,
            output_tokens=gen_tokens,
            truncated=gen_tokens >= limit,
            temperature=temperature,
            seed=seed,
            adapter=self.adapter_path,
        )

    def close(self) -> None:
        self._mx.clear_cache()
        del self.model
        del self.tok


class OllamaProvider(InferenceProvider):
    """Local or remote Ollama `/api/chat` provider."""

    def __init__(
        self,
        model_id: str,
        base_url: str = "http://127.0.0.1:11434",
        timeout: float = 120.0,
    ) -> None:
        self.name = "ollama"
        self.model_id = model_id
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def generate(
        self,
        prompt: str,
        system: str | None = None,
        max_tokens: int = 256,
        temperature: float = 0.0,
        seed: int = 42,
    ) -> GenerationResult:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        payload = {
            "model": self.model_id,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
                "seed": seed,
            },
        }
        start = time.monotonic()
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.post(f"{self.base_url}/api/chat", json=payload)
            resp.raise_for_status()
            data = resp.json()
        elapsed = time.monotonic() - start
        text = data.get("message", {}).get("content", "").strip()
        out_tokens = int(data.get("eval_count", len(text.split())))
        return GenerationResult(
            text=text,
            model=self.model_id,
            provider=self.name,
            seconds=elapsed,
            prompt_tokens=int(data.get("prompt_eval_count", len(prompt.split()))),
            output_tokens=out_tokens,
            truncated=data.get("done_reason") == "length" or out_tokens >= max_tokens,
            temperature=temperature,
            seed=seed,
        )


class OpenAICompatibleProvider(InferenceProvider):
    """Any OpenAI-compatible chat completions endpoint (vLLM, Together, OpenAI, etc.)."""

    def __init__(
        self,
        model_id: str,
        base_url: str,
        api_key_env: str = "OPENAI_API_KEY",
        timeout: float = 90.0,
    ) -> None:
        api_key = os.environ.get(api_key_env, "")
        if not api_key:
            raise EnvironmentError(
                f"Missing API key in environment variable '{api_key_env}'."
            )
        self.name = "openai_compatible"
        self.model_id = model_id
        self.base_url = base_url.rstrip("/")
        self._headers = {"Authorization": f"Bearer {api_key}"}
        self.timeout = timeout

    def generate(
        self,
        prompt: str,
        system: str | None = None,
        max_tokens: int = 256,
        temperature: float = 0.0,
        seed: int = 42,
    ) -> GenerationResult:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        payload = {
            "model": self.model_id,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "seed": seed,
        }
        start = time.monotonic()
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.post(
                f"{self.base_url}/chat/completions",
                headers=self._headers,
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()
        elapsed = time.monotonic() - start
        choice = data["choices"][0]
        usage = data.get("usage", {})
        return GenerationResult(
            text=choice["message"]["content"].strip(),
            model=self.model_id,
            provider=self.name,
            seconds=elapsed,
            prompt_tokens=int(usage.get("prompt_tokens", 0)),
            output_tokens=int(usage.get("completion_tokens", 0)),
            truncated=choice.get("finish_reason") == "length",
            temperature=temperature,
            seed=seed,
        )


class DeterministicRuleRewriter(InferenceProvider):
    """Lightweight offline fallback rewriter that strips fluff/openers without
    invoking an LLM or inventing facts.
    """

    name = "deterministic_rules"
    model_id = "rule-rewriter-v1"

    def generate(
        self,
        prompt: str,
        system: str | None = None,
        max_tokens: int = 256,
        temperature: float = 0.0,
        seed: int = 42,
    ) -> GenerationResult:
        start = time.monotonic()
        text = prompt.strip()
        text = re.sub(r"^(?:We are thrilled to announce[^.]*\.\s*)", "", text, flags=re.I)
        text = re.sub(
            r"^(?:In today's[^,]*,\s*(?:it is important to note that\s*)?)",
            "",
            text,
            flags=re.I,
        )
        text = text.replace("!", ".")
        text = re.sub(r"\s+", " ", text).strip()
        if text and text[0].islower() and not re.match(r"^(?:mctl|eBPF|systemd|p99|p95|p50|flyctl|gRPC)\b", text):
            text = text[0].upper() + text[1:]
        return GenerationResult(
            text=text,
            model=self.model_id,
            provider=self.name,
            seconds=time.monotonic() - start,
            prompt_tokens=len(prompt.split()),
            output_tokens=len(text.split()),
            truncated=False,
            temperature=0.0,
            seed=seed,
        )
