#!/usr/bin/env python
"""Stop hook — verificacion minima antes de dar el trabajo por terminado.

Comprueba senales baratas de que el repo queda coherente. No ejecuta el crew ni
construye el entorno pesado. Si detecta un problema, sale con codigo 2 y un mensaje:
Claude debe atenderlo antes de finalizar. Evita bucles con el flag stop_hook_active.
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def compileall_ok():
    src = os.path.join(ROOT, "src")
    if not os.path.isdir(src):
        return True, ""
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "compileall", "-q", src],
            capture_output=True, text=True, timeout=120,
        )
    except Exception:
        return True, ""  # fail-open: no bloquear por fallo del subproceso
    if proc.returncode != 0:
        return False, (proc.stdout or "") + (proc.stderr or "")
    return True, ""


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0

    # Evita recursion: si ya estamos en un stop hook activo, no re-bloquees.
    if data.get("stop_hook_active"):
        return 0

    ok, detail = compileall_ok()
    if not ok:
        sys.stderr.write(
            "[stop_gate] Hay errores de compilacion en src/. Corrige antes de finalizar:\n"
            + detail[:1500] + "\n"
        )
        return 2

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        sys.exit(0)
