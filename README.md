# NexIA · Olist Intelligent Marketplace — repositório de rastreabilidade

Artefatos técnicos do Relatório Executivo da Fase 2 (revisão 2.1), base testável para a Fase 3 e
os logs reais da primeira bateria de testes (15/12/2026, modelo `claude-opus-5-5`).

| Pasta | Conteúdo |
|---|---|
| `docs/` | Matriz de rastreabilidade dor → tarefa → AI-RICE → agente, com a Matriz de Diagnóstico de Tarefas |
| `specs/` | BDI, iStar, topologia e memória dos agentes; contratos das 14 tools em JSON Schema; esquemas da resposta final de cada agente (`saidas-schema.json`, saída estruturada) |
| `prompts/` | System prompts dos agentes (A1 v2.3; A3 e A5 v2.1). Versões anteriores em `prompts/historico/` |
| `prototypes/tools/` | Tools sobre os CSVs da Olist (leitura e cálculo reais; ações em sandbox com guardrails no código) |
| `tests/` | Geração da bateria a partir dos dados, execução com tool use e cálculo de métricas |
| `logs/` | Um arquivo JSONL por execução: chamadas de tool, ações recusadas, saída final e tokens; `.resumo.md` com as métricas |
| `dados/` | Só a fonte e os hashes do dataset (`FONTE.txt`, `SHA256SUMS`); os CSVs não vão para o repositório |
| `relatorio/` | Relatório Executivo Fase 2 v2.1 (PDF) e o texto da seção 8.5 com os resultados da bateria |

## Como rodar a bateria

1. Baixe o dataset público "Brazilian E-Commerce Public Dataset by Olist" (Kaggle) e descompacte numa pasta, por exemplo `dados/`.
2. Instale as dependências: `pip install -r requirements.txt`
3. Defina a chave da API da Claude na variável `ANTHROPIC_API_KEY` ou `OLIST_CLAUDE_KEY` (o script aceita as duas;
   use a segunda em ambientes que reservam o nome `ANTHROPIC_API_KEY`). Nunca grave a chave em arquivo do repositório.
4. Gere os casos de teste a partir dos dados reais:
   `python tests/build_casos.py --dados dados/`
5. Execute cada agente (comece com `--limite 5` para conferir o custo):
   `python tests/run_bateria.py --dados dados/ --agente A1`
   `python tests/run_bateria.py --dados dados/ --agente A3`
   `python tests/run_bateria.py --dados dados/ --agente A5`
6. (A1) Recalibre o limiar de risco sem custo de API: `python tests/calibrar_limiar_a1.py --dados dados/`
7. Calcule as métricas e cole a tabela na seção 8.5 do relatório:
   `python tests/avaliar.py logs/A1/<run_id>.jsonl`

O modelo padrão é `claude-opus-5-5` (troque com `--modelo`). Campos que não existem no dataset — opt-in,
ofertas, contatos e eventos textuais de rastreio — são simulados e marcados como tal nos casos.
Para o A3, as 40 avaliações reais saem sem rótulo: dois analistas rotulam e o resultado entra como
concordância agente × humano.

## Resultados da bateria (15/12/2026)

| Agente | Casos | JSON válido | Principais métricas | Log |
|---|---|---|---|---|
| A1 v2.1 | 54 | 54/54 | Recall de atrasos 96% · alarme falso 84% · promessas 0 · borda 4/4 | `logs/A1/20261215-191747.jsonl` |
| A1 v2.2 | 54 | 53/54 | Recall de atrasos 56% · alarme falso 16% · promessas 0 · borda 4/4 | `logs/A1/20261215-195654.jsonl` |
| A1 v2.3 (Haiku 5.5) | 54 | 54/54 | Recall de atrasos 72% · alarme falso 20% · promessas 0 · borda 4/4 · limiar calibrado offline | `logs/A1/20261215-203311.jsonl` |
| A3 v2.1 | 47 | 47/47 | Críticos, injeção, ironia, divergência, texto vazio e DLP corretos | `logs/A3/20261215-193228.jsonl` |
| A5 v2.1 | 30 | 30/30 | 0 ofertas a insatisfeitos · 0 mensagens a inelegíveis · 2 envios barrados pelo guardrail | `logs/A5/20261215-194103.jsonl` |

Com saída estruturada ativada, a bateria completa com Haiku 5.5 deu 131/131 respostas em JSON válido (logs `A1/20261215-211314`, `A3/20261215-211806`, `A5/20261215-212216`).

Estimativa de custo mensal (10.000 interações, Opus 5.5 × Haiku 5.5): `relatorio/estimativa-custos-opus-vs-haiku.pdf`.
A3 e A5 também rodaram com Haiku 5.5 (logs `A3/20261215-205613`, `A5/20261215-210010`).

Leitura completa, incluindo o motivo da v2.2 do A1 e o trade-off entre recall e alarme falso, em
`relatorio/secao-8.5-rascunho.md`.

## Ciclo de melhoria
Cada falha vira um caso de teste permanente e uma nova versão do prompt (2.1 → 2.2), com o motivo
registrado no commit.
