"""Render cygnus/agent.conf desde cygnus/agent.conf.template + .env.

Uso:
  python cygnus/render-agent-conf.py [--check]

- Lee .env de la raiz (si existe) + variables de entorno del sistema.
- Las del sistema mandan sobre .env. Soporta ${VAR:-default} y ${VAR}.
- Sin dependencias externas (stdlib).
- --check: solo valida que agent.conf este sincronizado, sin escribir.
"""
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = Path(__file__).resolve().parent / "agent.conf.template"
TARGET = Path(__file__).resolve().parent / "agent.conf"
ENV_FILE = ROOT / ".env"

PATTERN = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)(?::-(.*?))?\}")


def load_dotenv(path: Path) -> dict:
    values = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            values[key] = value
    return values


def render(text: str, env: dict) -> str:
    def repl(match: re.Match) -> str:
        key, default = match.group(1), match.group(2)
        if key in env:
            return env[key]
        if default is not None:
            return default
        raise KeyError(f"Variable {key} sin valor ni default en agent.conf.template")
    return PATTERN.sub(repl, text)


def main() -> int:
    check = "--check" in sys.argv
    if not TEMPLATE.exists():
        print(f"ERROR: no existe {TEMPLATE}", file=sys.stderr)
        return 1
    file_env = load_dotenv(ENV_FILE)
    merged = {**file_env, **os.environ}
    try:
        rendered = render(TEMPLATE.read_text(encoding="utf-8"), merged)
    except KeyError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if check:
        if not TARGET.exists() or TARGET.read_text(encoding="utf-8") != rendered:
            print("agent.conf desincronizado: ejecuta python cygnus/render-agent-conf.py")
            return 1
        print("agent.conf sincronizado con template + .env")
        return 0
    TARGET.write_text(rendered, encoding="utf-8")
    print(f"Generado {TARGET} desde template + {(ENV_FILE.name if ENV_FILE.exists() else 'env del sistema')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
