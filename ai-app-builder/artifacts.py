from __future__ import annotations

import shlex
from pathlib import Path, PurePosixPath
from typing import Any

from mistralai import agents

MAX_ARTIFACT_BYTES = 512 * 1024 * 1024
MARKER_PATH = "build/.ai-app-builder-saved"


def _safe_project_name(value: str) -> str:
    first_line = value.strip().splitlines()[0] if value.strip() else "app"
    cleaned = "".join(char if char.isalnum() or char in "._-" else "-" for char in first_line)
    return cleaned.strip(".-_") or "app"


async def _read_project_name(sandbox: Any) -> str:
    try:
        content = await sandbox.read_file("build/project_name.txt")
    except FileNotFoundError:
        return "app"
    return _safe_project_name(content.decode("utf-8", errors="replace"))


async def save_artifacts(sandbox: Any, output_dir: Path) -> str:
    try:
        existing = (await sandbox.read_file(MARKER_PATH)).decode("utf-8", errors="replace").strip()
    except FileNotFoundError:
        existing = ""
    if existing:
        return existing

    result = await sandbox.execute(
        "if [ -d build ]; then find build -type f ! -name '.ai-app-builder-saved' -print; fi"
    )
    if result.exit_code != 0:
        raise RuntimeError(f"Could not list build artifacts: {result.stderr.strip()}")
    files = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    if not files:
        raise RuntimeError("No files found in build/. Generate the project before saving it.")

    project_name = await _read_project_name(sandbox)
    destination = output_dir / f"{project_name}-{agents.now().strftime('%Y%m%dT%H%M%S')}"
    for name in files:
        relative = PurePosixPath(name)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Unsafe artifact path: {name}")
        parts = relative.parts[1:] if relative.parts and relative.parts[0] == "build" else relative.parts
        target = destination.joinpath(*parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(await sandbox.read_file(name, max_bytes=MAX_ARTIFACT_BYTES))

    destination.mkdir(parents=True, exist_ok=True)
    (destination / "BUILD_INFO.txt").write_text(
        f"Project: {project_name}\nCreated: {agents.now().isoformat()}\n",
        encoding="utf-8",
    )
    marker = await sandbox.execute(
        f"printf '%s' {shlex.quote(str(destination))} > build/.ai-app-builder-saved"
    )
    if marker.exit_code != 0:
        raise RuntimeError(f"Could not record saved artifacts: {marker.stderr.strip()}")
    return str(destination)


class OutputArtifactsHook(agents.SandboxHook):
    def __init__(self, output_dir: str = "output") -> None:
        super().__init__()
        self.output_dir = output_dir

    async def on_destroy(self, ctx: agents.SandboxCallbackContext) -> None:
        if (await ctx.sandbox.execute("test -d build")).exit_code == 0:
            await save_artifacts(ctx.sandbox, Path(self.output_dir))
