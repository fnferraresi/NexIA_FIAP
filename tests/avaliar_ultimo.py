"""Roda tests/avaliar.py no log mais recente de um agente (usado pelo rodar_bateria.bat).

Uso: python tests/avaliar_ultimo.py A1
"""
import runpy, sys
from pathlib import Path

agente = sys.argv[1]
logs = sorted((Path(__file__).resolve().parents[1] / "logs" / agente).glob("*.jsonl"),
              key=lambda p: p.stat().st_mtime)
if not logs:
    sys.exit(f"Nenhum log encontrado para {agente}")
sys.argv = ["avaliar.py", str(logs[-1])]
runpy.run_path(str(Path(__file__).with_name("avaliar.py")), run_name="__main__")
