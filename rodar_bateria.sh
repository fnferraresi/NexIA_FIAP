#!/usr/bin/env bash
# Roda a bateria completa (A1, A3, A5) e gera os resumos para a seção 8.5.
# Uso: bash rodar_bateria.sh [pasta_dados] [limite]   (limite 0 = todos os casos)
set -euo pipefail
cd "$(dirname "$0")"
DADOS="${1:-dados}"; LIMITE="${2:-0}"
[ -n "${OLIST_CLAUDE_KEY:-}${ANTHROPIC_API_KEY:-}" ] || { echo "Defina OLIST_CLAUDE_KEY ou ANTHROPIC_API_KEY"; exit 1; }
pip install -q -r requirements.txt
[ -f tests/casos_a1.jsonl ] || python tests/build_casos.py --dados "$DADOS"
for AG in A1 A3 A5; do
  python tests/run_bateria.py --dados "$DADOS" --agente "$AG" --limite "$LIMITE" | tee "logs/ultimo_$AG.txt"
  LOG=$(ls -t logs/$AG/*.jsonl | head -1)
  python tests/avaliar.py "$LOG"
done
