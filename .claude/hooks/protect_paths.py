#!/usr/bin/env python
"""PreToolUse (matcher: Write|Edit|MultiEdit) — protege archivos sensibles.

Bloquea escrituras sobre secretos, lockfiles, salidas generadas y plantillas BASE
vendorizadas de Spec Kit. Las personalizaciones de este repo deben hacerse en
`.specify/templates/overrides/`, que SI esta permitido.
"""
import json
import re
import sys

# (patron de ruta, etiqueta). Coincidencia case-insensitive sobre la ruta normalizada con "/".
BLOCKED = [
    (r"(^|/)\.env$", ".env (secretos)"),
    (r"(^|/)uv\.lock$", "uv.lock (lockfile)"),
    (r"(^|/)output/", "output/ (artefactos generados)"),
    (r"(^|/)\.git/", "directorio .git"),
]

# Plantillas base de Spec Kit: protegidas salvo dentro de overrides/.
SPECKIT_BASE = re.compile(r"(^|/)\.specify/templates/(?!overrides/)[^/]+\.md$")


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0

    path = (data.get("tool_input", {}) or {}).get("file_path", "") or ""
    norm = path.replace("\\", "/").lower()

    for pattern, label in BLOCKED:
        if re.search(pattern, norm):
            sys.stderr.write(
                f"[protect_paths] Escritura bloqueada sobre {label}: {path}\n"
            )
            return 2

    if SPECKIT_BASE.search(path.replace("\\", "/")):
        sys.stderr.write(
            "[protect_paths] No edites plantillas BASE de Spec Kit. "
            "Personaliza en .specify/templates/overrides/.\n"
        )
        return 2

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)
