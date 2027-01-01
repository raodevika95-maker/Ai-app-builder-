# AI App Builder

A local [Mistral Agents SDK](https://docs.mistral.ai/studio/agents/overview) agent that generates AI web apps and native Kotlin Android projects. It runs builds in a local Docker sandbox and saves source and APK artifacts under `output/`.

The agent does not use GitHub or deploy applications automatically.

## Prerequisites

- Docker with a running daemon
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- [Mistral CLI](https://docs.mistral.ai/studio/mistral-cli#install)

Build the sandbox image once:

```bash
docker build -f Dockerfile.sandbox -t ai-app-builder-sandbox:local .
```

## Configure a provider

Copy `.env.example` to `.env` and set only the variables for your provider. Never commit `.env`.

Mistral:

```bash
export APP_BUILDER_PROVIDER=mistral
export MISTRAL_API_KEY=your-key
```

Grok:

```bash
export APP_BUILDER_PROVIDER=grok
export XAI_API_KEY=your-key
```

Sarvam:

```bash
export APP_BUILDER_PROVIDER=sarvam
export SARVAM_API_KEY=your-key
```

The defaults are Grok `grok-4.7` at `https://api.grok.com/v1` and Sarvam `sarvam-105b` at `https://api.sarvam.ai/v2`. Override `GROK_MODEL`, `GROK_BASE_URL`, `SARVAM_MODEL`, or `SARVAM_BASE_URL` when needed.

For another OpenAI-compatible provider:

```bash
export APP_BUILDER_PROVIDER=custom
export CUSTOM_MODEL=your-model
export CUSTOM_BASE_URL=https://your-provider.example/v1
export CUSTOM_API_KEY_ENV_VAR=YOUR_PROVIDER_API_KEY
```

`CUSTOM_API_KEY_ENV_VAR` is the name of the environment variable containing the key, not the key itself.

## Run

```bash
uv run --env-file .env agents info
uv run --env-file .env agents chat
```

Ask for a web app or a native Android app. The agent works in `/workspace/build`, runs tests and builds, and calls `save_build` when finished. Ending the chat also triggers a cleanup hook that saves any remaining build artifacts.

Generated files are written to `output/<project>-<timestamp>/`. Android debug APKs are included when `./gradlew assembleDebug` succeeds.

## Test

```bash
uv run pytest
```
