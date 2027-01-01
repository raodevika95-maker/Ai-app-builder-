from __future__ import annotations

import os
from pathlib import Path

from mistralai import agents

from artifacts import OutputArtifactsHook, save_artifacts
from providers import provider_from_env

INSTRUCTIONS = """You are an AI app builder for web apps and native Android apps.
Ask at most three clarifying questions when requirements are missing. Choose a web project for user-facing web apps and a native Kotlin project for Android apps.
Work in /workspace/build and write the app name to build/project_name.txt.
For web apps, create a runnable project with tests and a README. For Android apps, create a native Kotlin project with tests and a README, then run ./gradlew assembleDebug.
Run the relevant tests and builds. Never use GitHub or deploy anything. Never include API keys or secrets in generated files.
When the project and artifacts are ready, call save_build to copy them to the local output folder. If a build fails, report the error and do not claim success.
"""


def _sandbox() -> agents.LocalDockerSandbox:
    return agents.LocalDockerSandbox(
        image=os.getenv("APP_BUILDER_SANDBOX_IMAGE", "ai-app-builder-sandbox:local"),
        network=agents.Network.all(),
        access="full",
        default_exec_timeout_seconds=1200,
        hooks=[OutputArtifactsHook(output_dir=os.getenv("APP_BUILDER_OUTPUT_DIR", "output"))],
    )


@agents.tool
async def save_build(ctx: agents.ToolCallbackContext, /) -> str:
    """Save the generated project and build artifacts to the local output folder."""
    return await save_artifacts(ctx.sandbox, Path(os.getenv("APP_BUILDER_OUTPUT_DIR", "output")))


def create_agent() -> agents.Agent:
    provider = provider_from_env()
    completion = provider.completion_config()
    options = {"completion": completion} if completion is not None else {"provider": provider.name}
    return agents.Agent(
        model=provider.model,
        name="ai-app-builder",
        instructions=INSTRUCTIONS,
        tools=[save_build],
        environment=_sandbox(),
        max_iterations=40,
        **options,
    )


agent = create_agent()
