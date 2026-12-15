"""Diagnostica a conexão com a API da Claude sem exibir a chave.

Uso: python tests/diagnostico.py
Mostra o formato da chave (sem o conteúdo), variáveis que desviam a conexão e a resposta crua da API.
"""
import os, sys

import re

import httpx

MODELO = sys.argv[1] if len(sys.argv) > 1 else "claude-opus-5-5"
chave = os.environ.get("ANTHROPIC_API_KEY", "")
print("== Chave ==")
print("  tamanho:", len(chave))
print("  começa com sk-ant-api:", chave.startswith("sk-ant-api"))
print("  espaços ou quebras nas pontas:", chave != chave.strip())
print("  aspas:", '"' in chave or "'" in chave)
print("  caracteres fora do padrão:", any(not (c.isascii() and (c.isalnum() or c in "-_")) for c in chave))

print("== Variáveis que mudam o destino da conexão ==")
for v in ["ANTHROPIC_BASE_URL", "ANTHROPIC_AUTH_TOKEN", "HTTPS_PROXY", "https_proxy", "HTTP_PROXY",
          "http_proxy", "ALL_PROXY", "SSL_CERT_FILE", "REQUESTS_CA_BUNDLE"]:
    if os.environ.get(v):
        valor = re.sub(r'//[^@/]+@', '//***@', os.environ[v])  # esconde usuário e senha do proxy
        print(f"  {v} definida: {valor if 'PROXY' in v.upper() or 'URL' in v else '(oculta)'}")
base = os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com").rstrip("/")
print("  destino:", base)

print("== Chamada crua ==")
try:
    r = httpx.post(f"{base}/v1/messages", timeout=60,
                   headers={"x-api-key": chave.strip(), "anthropic-version": "2023-06-01",
                            "content-type": "application/json"},
                   json={"model": MODELO, "max_tokens": 16,
                         "messages": [{"role": "user", "content": "Responda apenas: ok"}]})
    print("  status:", r.status_code)
    for h in ["server", "request-id", "cf-ray", "via", "x-should-retry"]:
        if h in r.headers:
            print(f"  {h}: {r.headers[h]}")
    print("  corpo:", r.text[:1500] or "(vazio)")
except Exception as e:
    print("  falhou antes de responder:", type(e).__name__, e)
