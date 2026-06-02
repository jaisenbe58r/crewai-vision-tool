#!/usr/bin/env python
"""PreToolUse (matcher: Bash) — bloquea comandos destructivos o sobre rutas protegidas.

Protocolo de hooks de Claude Code: lee un JSON por stdin, sale con codigo 2 y un
mensaje en stderr para BLOQUEAR la accion. Cualquier error interno hace fail-open
(exit 0) para no romper la sesion.
"""
import json
import re
import sys

# Patrones de comandos peligrosos (regex, case-insensitive).
DANGEROUS = [
    (r"\brm\s+(-[a-z]*r[a-z]*f|-[a-z]*f[a-z]*r)\b", "rm recursivo/forzado"),
    (r"\bremove-item\b.*-recurse.*-force", "Remove-Item -Recurse -Force"),
    (r"\bgit\s+push\b.*(--force|-f)\b", "git push forzado"),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard"),
    (r"\bgit\s+clean\s+-[a-z]*f", "git clean -f"),
    (r"\bgit\s+checkout\s+--\s+\.", "git checkout -- . (descarta cambios)"),
    (r">\s*\.env\b", "escritura sobre .env"),
    (r"\bdel\b.*/s\b", "del /s recursivo"),
    (r"\bformat\b\s+[a-z]:", "format de disco"),
]

# Rutas que ningun comando deberia tocar/borrar.
PROTECTED = [
    (r"\.env(\b|$)", ".env (secretos)"),
    (r"\buv\.lock\b", "uv.lock"),
    (r"[\\/]\.git[\\/]", "directorio .git"),
]


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0  # fail-open

    cmd = (data.get("tool_input", {}) or {}).get("command", "") or ""
    low = cmd.lower()

    for pattern, label in DANGEROUS:
        if re.search(pattern, low):
            sys.stderr.write(
                f"[block_destructive] Comando bloqueado ({label}). "
                f"Si es intencional, pide confirmacion explicita al usuario.\n"
            )
            return 2

    for pattern, label in PROTECTED:
        if re.search(pattern, low):
            sys.stderr.write(
                f"[block_destructive] Comando toca ruta protegida ({label}). Bloqueado.\n"
            )
            return 2

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)
