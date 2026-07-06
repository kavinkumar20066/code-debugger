# =============================================================================
# backend/app/utils/code_runner.py
# =============================================================================
import asyncio
import logging
import os
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

@dataclass
class ExecutionResult:
    stdout: str = ""
    stderr: str = ""
    exit_code: int = 0
    has_error: bool = False
    execution_ms: float = 0.0
    timed_out: bool = False

LANGUAGE_CONFIGS = {
    "python": {
        "extension": ".py",
        "runner": "interpreted",
        "compile": None,
        "run": [sys.executable, "{source_file}"],
    },
    "javascript": {
        "extension": ".js",
        "runner": "interpreted",
        "compile": None,
        "run": ["node", "{source_file}"],
    },
    "typescript": {
        "extension": ".ts",
        "runner": "interpreted",
        "compile": None,
        "run": ["npx", "ts-node", "--skip-project", "{source_file}"],
    },
    "java": {
        "extension": ".java",
        "runner": "compiled",
        "compile": ["javac", "{source_file}"],
        "run": ["java", "-cp", "{dir}", "Main"],
        "class_name": "Main",
    },
    "cpp": {
        "extension": ".cpp",
        "runner": "compiled",
        "compile": ["g++", "-o", "{executable}", "{source_file}", "-std=c++17"],
        "run": ["{executable}"],
    },
    "c++": {
        "extension": ".cpp",
        "runner": "compiled",
        "compile": ["g++", "-o", "{executable}", "{source_file}", "-std=c++17"],
        "run": ["{executable}"],
    },
}

class CodeRunner:
    def __init__(self, timeout: int = None):
        self.timeout = timeout or settings.code_execution_timeout

    async def execute(self, code: str, language: str) -> ExecutionResult:
        lang_key = language.lower().strip()
        if lang_key not in LANGUAGE_CONFIGS:
            return ExecutionResult(
                stderr=f"Unsupported language: {language}.",
                exit_code=1,
                has_error=True,
            )

        config = LANGUAGE_CONFIGS[lang_key]

        with tempfile.TemporaryDirectory(prefix="proactive_ide_") as tmpdir:
            try:
                return await self._execute_in_dir(code, config, tmpdir)
            except Exception as e:
                logger.exception(f"Code execution failed unexpectedly: {e}")
                return ExecutionResult(
                    stderr=f"Internal execution error: {str(e)}",
                    exit_code=1,
                    has_error=True,
                )

    async def _execute_in_dir(self, code: str, config: dict, tmpdir: str) -> ExecutionResult:
        ext = config["extension"]
        base_name = config.get("class_name", "solution")
        source_path = Path(tmpdir) / f"{base_name}{ext}"
        executable_path = Path(tmpdir) / "solution"

        if "class_name" in config:
            code = self._ensure_java_class_name(code, config["class_name"])

        source_path.write_text(code, encoding="utf-8")

        if config.get("compile"):
            compile_cmd = [
                part.format(source_file=str(source_path), executable=str(executable_path), dir=tmpdir)
                for part in config["compile"]
            ]
            compile_result = await self._run_subprocess(compile_cmd, tmpdir)
            if compile_result.exit_code != 0:
                return ExecutionResult(
                    stderr=f"Compilation Error:\n{compile_result.stderr}",
                    exit_code=compile_result.exit_code,
                    has_error=True,
                    execution_ms=compile_result.execution_ms,
                )

        run_cmd = [
            part.format(source_file=str(source_path), executable=str(executable_path), dir=tmpdir)
            for part in config["run"]
        ]

        return await self._run_subprocess(run_cmd, tmpdir)

    async def _run_subprocess(self, cmd: list[str], cwd: str) -> ExecutionResult:
        start_time = time.perf_counter()
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=cwd,
            )

            try:
                stdout_bytes, stderr_bytes = await asyncio.wait_for(
                    process.communicate(), timeout=self.timeout
                )
                elapsed_ms = (time.perf_counter() - start_time) * 1000

                stdout = stdout_bytes.decode("utf-8", errors="replace").strip()
                stderr = stderr_bytes.decode("utf-8", errors="replace").strip()
                exit_code = process.returncode

                has_error = exit_code != 0 or self._stderr_contains_exception(stderr)

                return ExecutionResult(
                    stdout=stdout,
                    stderr=stderr,
                    exit_code=exit_code,
                    has_error=has_error,
                    execution_ms=round(elapsed_ms, 2),
                )
            except asyncio.TimeoutError:
                try:
                    process.kill()
                    await process.communicate()
                except Exception:
                    pass
                elapsed_ms = (time.perf_counter() - start_time) * 1000
                return ExecutionResult(
                    stderr=f"Execution timed out after {self.timeout} seconds.",
                    exit_code=124,
                    has_error=True,
                    execution_ms=round(elapsed_ms, 2),
                    timed_out=True,
                )
        except FileNotFoundError as e:
            return ExecutionResult(
                stderr=f"Runtime not found: {e}.",
                exit_code=127,
                has_error=True,
            )

    @staticmethod
    def _stderr_contains_exception(stderr: str) -> bool:
        exception_patterns = [
            "Traceback (most recent call last)", "Exception in thread", "Error:",
            "error:", "Segmentation fault", "ReferenceError", "TypeError",
            "SyntaxError", "NameError", "IndexError", "KeyError", "AttributeError",
            "ZeroDivisionError", "NullPointerException", "ArrayIndexOutOfBoundsException",
        ]
        return any(pattern in stderr for pattern in exception_patterns)

    @staticmethod
    def _ensure_java_class_name(code: str, class_name: str) -> str:
        import re
        modified = re.sub(r"public\s+class\s+\w+", f"public class {class_name}", code, count=1)
        if "public class" not in modified:
            modified = f"public class {class_name} {{\n    public static void main(String[] args) {{\n{code}\n    }}\n}}"
        return modified

code_runner = CodeRunner()
