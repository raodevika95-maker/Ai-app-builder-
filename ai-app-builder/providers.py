from __future__ import annotations

import os
from dataclasses import dataclass

from mistralai.vibe.harness.runtime.completion.providers.openai import OpenAICompletionConfig


@dataclass(frozen=True)
class ProviderConfig:
    name: str
    model: str
    api_key_env_var: str
    base_url: str | None = None

    def completion_config(self) -> OpenAICompletionConfig | None:
        if self.base_url is None:
            return None
        return OpenAICompletionConfig(
            model=self.model,
            api_key_env_var=self.api_key_env_var,
            base_url=self.base_url,
        )


def _value(name: str, default: str) -> str:
    return os.getenv(name, "").strip() or default


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"{name} is required when APP_BUILDER_PROVIDER=custom")
    return value


def provider_from_env() -> ProviderConfig:
    name = _value("APP_BUILDER_PROVIDER", "mistral").lower()
    if name == "mistral":
        return ProviderConfig(
            name=name,
            model=_value("MISTRAL_MODEL", "mistral-large-latest"),
            api_key_env_var="MISTRAL_API_KEY",
        )
    if name == "grok":
        return ProviderConfig(
            name=name,
            model=_value("GROK_MODEL", "grok-4.7"),
            api_key_env_var="XAI_API_KEY",
            base_url=_value("GROK_BASE_URL", "https://api.grok.com/v1"),
        )
    if name == "sarvam":
        return ProviderConfig(
            name=name,
            model=_value("SARVAM_MODEL", "sarvam-105b"),
            api_key_env_var="SARVAM_API_KEY",
            base_url=_value("SARVAM_BASE_URL", "https://api.sarvam.ai/v2"),
        )
    if name == "openai":
        return ProviderConfig(
            name=name,
            model=_value("OPENAI_MODEL", "gpt-4.1"),
            api_key_env_var="OPENAI_API_KEY",
            base_url=_value("OPENAI_BASE_URL", "https://api.openai.com/v1"),
        )
    if name == "anthropic":
        return ProviderConfig(
            name=name,
            model=_value("ANTHROPIC_MODEL", "claude-sonnet-4-5"),
            api_key_env_var="ANTHROPIC_API_KEY",
        )
    if name == "custom":
        return ProviderConfig(
            name=name,
            model=_required("CUSTOM_MODEL"),
            api_key_env_var=_required("CUSTOM_API_KEY_ENV_VAR"),
            base_url=_required("CUSTOM_BASE_URL"),
        )
    supported = "mistral, grok, sarvam, openai, anthropic, custom"
    raise ValueError(f"Unsupported APP_BUILDER_PROVIDER={name!r}. Choose one of: {supported}")
