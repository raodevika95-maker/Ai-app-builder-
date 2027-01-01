# AI App Builder

A local AI app-builder agent for generating web apps and native Android projects.

The agent project is in [`ai-app-builder/`](ai-app-builder/). It supports Mistral, Grok, Sarvam, OpenAI, Anthropic, and custom OpenAI-compatible providers through environment variables.

A minimal native Android sample is in [`android-sample/`](android-sample/). The [GitHub Actions workflow](.github/workflows/android-apk.yml) builds its debug APK on relevant pushes and pull requests and uploads it as the `ai-app-builder-sample-apk` artifact.
