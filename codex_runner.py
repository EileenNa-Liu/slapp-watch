"""Call a signed-in Codex CLI with an explicit output schema."""
import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def obj(**properties):
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


def array(items):
    return {"type": "array", "items": items}


STRING = {"type": "string"}
NUMBER = {"type": "integer"}


def ask(instructions, data, schema, *, web=False):
    with TemporaryDirectory(prefix="open-law-") as directory:
        root = Path(directory)
        schema_path, answer_path = root / "schema.json", root / "answer.json"
        schema_path.write_text(json.dumps(schema), encoding="utf-8")
        command = [os.environ.get("CODEX_BIN", "codex"), "-a", "never"]
        command += ["--search"] if web else ["-c", 'web_search="disabled"']
        command += [
            "exec", "--ephemeral", "--skip-git-repo-check", "--sandbox", "read-only",
            "--output-schema", str(schema_path), "--output-last-message", str(answer_path), "-",
        ]
        try:
            result = subprocess.run(
                command, cwd=root, input=instructions + "\n\nDATA (JSON):\n" +
                json.dumps(data, ensure_ascii=False), text=True,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900,
            )
        except FileNotFoundError as error:
            raise ValueError("Codex CLI is missing. Run codex login or set CODEX_BIN to its path.") from error
        if result.returncode or not answer_path.exists():
            raise ValueError("Codex did not return an answer. Check codex login status and try again.")
        return json.loads(answer_path.read_text(encoding="utf-8"))
