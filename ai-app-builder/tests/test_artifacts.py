import asyncio
from pathlib import Path
from types import SimpleNamespace

import pytest

from artifacts import OutputArtifactsHook, save_artifacts


class FakeSandbox:
    def __init__(self, files):
        self.files = files

    async def execute(self, command, **kwargs):
        if command == "test -d build":
            return SimpleNamespace(exit_code=0, stdout="", stderr="")
        if command.startswith("if [ -d build ]"):
            return SimpleNamespace(exit_code=0, stdout="\n".join(self.files), stderr="")
        if command.startswith("printf"):
            return SimpleNamespace(exit_code=0, stdout="", stderr="")
        raise AssertionError(command)

    async def read_file(self, path, max_bytes=1024 * 1024):
        if path not in self.files:
            raise FileNotFoundError(path)
        return self.files[path]


def test_save_artifacts_copies_project_and_apk(tmp_path):
    files = {
        "build/project_name.txt": b"My App\n",
        "build/app/main.py": b"print('hello')\n",
        "build/app/build/outputs/apk/debug/app-debug.apk": b"apk-bytes",
    }
    destination = Path(asyncio.run(save_artifacts(FakeSandbox(files), tmp_path)))
    assert destination.parent == tmp_path
    assert destination.name.startswith("My-App-")
    assert (destination / "app/main.py").read_bytes() == b"print('hello')\n"
    assert (destination / "app/build/outputs/apk/debug/app-debug.apk").read_bytes() == b"apk-bytes"
    assert (destination / "BUILD_INFO.txt").exists()


def test_save_artifacts_requires_files(tmp_path):
    with pytest.raises(RuntimeError, match="No files found"):
        asyncio.run(save_artifacts(FakeSandbox({}), tmp_path))


def test_output_hook_round_trip():
    hook = OutputArtifactsHook(output_dir="output")
    restored = OutputArtifactsHook.from_unified_state(hook.to_unified_state())
    assert restored.output_dir == "output"
