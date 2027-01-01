import pytest

from main import create_agent
from providers import provider_from_env
from mistralai.vibe.harness.runtime.completion.providers.openai import OpenAICompletionConfig


def test_grok_provider(monkeypatch):
    monkeypatch.setenv("APP_BUILDER_PROVIDER", "grok")
    monkeypatch.setenv("XAI_API_KEY", "test-xai-key")
    config = provider_from_env()
    assert config.model == "grok-4.7"
    assert config.api_key_env_var == "XAI_API_KEY"
    assert config.base_url == "https://api.grok.com/v1"
    agent = create_agent()
    assert isinstance(agent.completion, OpenAICompletionConfig)
    assert agent.completion.api_key_env_var == "XAI_API_KEY"


def test_sarvam_provider(monkeypatch):
    monkeypatch.setenv("APP_BUILDER_PROVIDER", "sarvam")
    monkeypatch.setenv("SARVAM_API_KEY", "test-sarvam-key")
    config = provider_from_env()
    assert config.model == "sarvam-105b"
    assert config.api_key_env_var == "SARVAM_API_KEY"
    assert config.base_url == "https://api.sarvam.ai/v2"
    agent = create_agent()
    assert isinstance(agent.completion, OpenAICompletionConfig)
    assert agent.completion.base_url == "https://api.sarvam.ai/v2"


def test_custom_provider_requires_configuration(monkeypatch):
    monkeypatch.setenv("APP_BUILDER_PROVIDER", "custom")
    monkeypatch.delenv("CUSTOM_MODEL", raising=False)
    monkeypatch.delenv("CUSTOM_BASE_URL", raising=False)
    monkeypatch.delenv("CUSTOM_API_KEY_ENV_VAR", raising=False)
    with pytest.raises(ValueError, match="CUSTOM_MODEL"):
        provider_from_env()


def test_mistral_provider_uses_builtin(monkeypatch):
    monkeypatch.setenv("APP_BUILDER_PROVIDER", "mistral")
    agent = create_agent()
    assert agent.provider == "mistral"
    assert agent.completion is None
