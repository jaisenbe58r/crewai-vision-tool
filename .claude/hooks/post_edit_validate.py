#!/usr/bin/env python
"""PostToolUse (matcher: Write|Edit|MultiEdit) — valida el archivo recien editado.

Validaciones ligeras de stdlib (sin construir el entorno pesado del proyecto):
  - .py   -> compilacion de sintaxis (py_compile)
  - .json -> json.load
  - .yaml -> PyYAML si esta disponible (best-effort, fail-open si no)
  - .md   -> aviso si quedan placeholders criticos sin resolver

Exit 2 + stderr devuelve feedback accionable a Claude. Fail-open ante errores internos.
"""
import json
import os
import sys

CRITICAL_PLACEHOLDERS = ("[NEEDS CLARIFICATION", "TODO(critical)", "<<<", ">>>>")


def validate_python(path: str):
    import py_compile
    try:
        py_compile.compile(path, doraise=True)
    except py_compile.PyCompileError as exc:
        return f"Error de sintaxis Python en {path}:\n{exc.msg}"
    return None


def validate_json(path: str):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            json.load(fh)
    except Exception as exc:
        return f"JSON invalido en {path}: {exc}"
    return None


def validate_yaml(path: str):
    try:
        import yaml  # type: ignore
    except Exception:
        return None  # PyYAML no disponible en el interprete del hook -> se omite
    try:
        with open(path, "r", encoding="utf-8") as fh:
            list(yaml.safe_load_all(fh))
    except Exception as exc:
        return f"YAML invalido en {path}: {exc}"
    return None


def validate_markdown(path: str):
    # Solo avisa (no bloquea) en artefactos finales de specs/.specify.
    norm = path.replace("\\", "/")
    if "/specs/" not in norm and "/.specify/" not in norm:
        return None
    try:
        with open(path, "r", encoding="utf-8") as fh:
            text = fh.read()
    except Exception:
        return None
    hits = [p for p in CRITICAL_PLACEHOLDERS if p in text]
    if hits:
        return (
            f"[aviso] {path} contiene marcadores sin resolver: {', '.join(hits)}. "
            "Resuelvelos antes de pasar a plan/implementacion."
        )
    return None


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0

    path = (data.get("tool_input", {}) or {}).get("file_path", "") or ""
    if not path or not os.path.isfile(path):
        return 0

    ext = os.path.splitext(path)[1].lower()
    msg = None
    if ext == ".py":
        msg = validate_python(path)
    elif ext == ".json":
        msg = validate_json(path)
    elif ext in (".yaml", ".yml"):
        msg = validate_yaml(path)
    elif ext in (".md", ".markdown"):
        msg = validate_markdown(path)

    if msg:
        sys.stderr.write(f"[post_edit_validate] {msg}\n")
        return 2
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)
