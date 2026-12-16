# Base de conhecimento do A3 Voz do Cliente

Mesmo conteúdo carregado nas duas plataformas (n8n e Dify). Inventário, curadoria, corte e busca em
`docs/fase3/02_inventario_base_conhecimento.md`.

| Arquivo | Fonte | Como entra no agente | Situação |
|---|---|---|---|
| `K3_dicionario_causas.md` | NexIA, a partir da taxonomia do prompt v2.1 | Base vetorial, 1 trecho por causa | v1 |
| `K4_exemplos_rotulados.jsonl` | Avaliações reais com rótulo humano | Base vetorial, 1 trecho por exemplo | **Pendente**: depende da dupla rotulagem (40 avaliações já separadas em `tests/casos_a3.jsonl`, meta de 200) |
| `K5_politica_criticidade.md` | NexIA, a partir das alçadas da seção 7.2 do relatório | Base vetorial, 1 trecho por seção | v1, **fictícia** |
| `K6_politica_trocas_FICTICIA.md` | NexIA, com base no Código de Defesa do Consumidor | Base vetorial, 1 trecho por seção | v1, **fictícia** |
| `K7_indicadores_categoria.json` | Calculado do dataset por `prototypes/a3-low-code/gerar_k7_indicadores.py` | Nó de código (ferramenta `consultar_indicadores`), **não** base vetorial | v1 |

Regra de entrada de documento: dono, data e versão; sem contradição com outro documento; sem dado
pessoal; documento fictício com "FICTÍCIO" no título.
