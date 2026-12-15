# 01 · Matriz de rastreabilidade — Dor → Tarefa → Diagnóstico → AI-RICE → Brief → Agente

> Fonte: Relatório Executivo Olist Fase 2 (seções 2, 4, 5, 6 e 8). Rascunho inicial para a Fase 3.
> Cada linha liga uma dor medida no dataset a uma tarefa, ao tipo de solução escolhido pela
> Matriz de Diagnóstico de Tarefas (4 perguntas, nesta ordem) e ao agente que a executa.

## 1. Da dor ao agente

| ID | Dor (evidência no dataset) | Etapa SIPOC | Agente | AI-RICE (R × I × C ÷ E) | Horizonte | Indicador de negócio | Critério de encerramento |
|---|---|---|---|---|---|---|---|
| D1 | Atraso derruba a nota de 4,29 para 2,57; 45,2% dos atrasados dão nota 1; 7.826 pedidos e R$ 1,35 mi | Process: transporte → entrega | A1 Guardião de Entregas | 76.000 × 3 × 0,8 ÷ 4 = **45.600** | H1 (Agora) | Nota dos atrasados (SLA/NPS); % nota 1 | Nota do grupo tratado ≤ controle + 0,3 após 8 semanas |
| D2 | 40.977 comentários sem leitura sistemática; 10.890 com nota 1–2; R$ 2,63 mi em detratores | Output: avaliação publicada | A3 Voz do Cliente | 31.000 × 2 × 1,0 ÷ 2 = **31.000** | H1 (Agora) | % detratores (NPS); tempo até detectar padrão | Concordância com analistas < 80% após 2 ajustes → volta ao nível 0 |
| D4 | Recompra de 3,05%; 92.507 de 95.420 clientes compraram uma vez | Customer: pós-compra | A5 Retenção e Recompra | 73.000 × 3 × 0,5 ÷ 5 = **21.900** | H2 (Em seguida) | Taxa de recompra (Churn/Retenção); descadastro | Sem ganho significativo contra o controle em 12 semanas |

## 2. Matriz de Diagnóstico de Tarefas (por que cada tarefa é — ou não é — do agente)

Ordem das perguntas: (1) regra estável e completa? → automação determinística · (2) informação não
estruturada ou padrão? → IA cognitiva/assistiva · (3) vários passos, decisões e sistemas? → agente ·
(4) consequência exige responsável? → humano apoiado por IA.

| Agente | Tarefa | Q1 Regra | Q2 Cognitiva | Q3 Agente | Q4 Humano | Solução escolhida | Onde fica |
|---|---|---|---|---|---|---|---|
| A1 | Calcular percentis P75/P90 da rota | Sim | — | — | — | Script SQL/pandas (batch diário) | Tool `obter_historico_rota` |
| A1 | Varrer pedidos a cada 6 h e sinalizar desvio | Sim | — | — | — | Regra determinística (n8n/cron) | Tool `calcular_sinais_atraso` |
| A1 | Interpretar eventos de rastreio em texto livre (ex.: "objeto aguardando retirada", "endereço não localizado") | Não | Sim | — | — | LLM | Raciocínio do agente |
| A1 | Decidir a ação: avisar, abrir chamado, esperar, escalar — combinando sinais conflitantes | Não | Sim | Sim | — | **Agente** | Raciocínio + tools |
| A1 | Redigir aviso personalizado ao cliente | Não | Sim | — | — | LLM com guardrails de tom | Raciocínio do agente |
| A1 | Compensação, reenvio, troca de transportadora | — | — | — | Sim | Humano (Logística) com recomendação do agente | Alçada 7.2 |
| A3 | Classificar sentimento e causa-raiz do comentário | Não | Sim | — | — | LLM (ou SLM ajustado em H2) | Raciocínio do agente |
| A3 | Detectar padrão emergente por vendedor/categoria | Parcial | Sim | Sim | — | Agente: agrega via tool, interpreta e decide se alerta | Tool `agregar_causas` + raciocínio |
| A3 | Advertir ou penalizar vendedor | — | — | — | Sim | Humano (Seller Success) | Alçada 7.2 |
| A5 | Verificar opt-in e intervalo de 15 dias | Sim | — | — | — | Regra determinística (guardrail duro) | Tool `verificar_elegibilidade_contato` |
| A5 | Calcular propensão (nota × recência) | Sim (H1) → modelo (H2) | — | — | — | Regra → Narrow AI (RFM / regressão, scikit-learn) | Tool `calcular_propensao` |
| A5 | Escolher abordagem, categorias e mensagem para o perfil | Não | Sim | Sim | — | **Agente** | Raciocínio + tools |
| A5 | Conceder cupom ou condição nova | — | — | — | Sim | Humano (CRM) | Alçada 7.2 |

**Leitura:** as regras numéricas que estavam dentro dos prompts 2.0 (percentil, propensão, opt-in)
passam para tools determinísticas. O agente recebe os resultados e decide o que fazer — que é a
parte que justifica um agente.

## 3. Rastreio de artefatos

| Agente | Brief (relatório) | Jornada | Prompt | Tools | Testes | Logs de execução |
|---|---|---|---|---|---|---|
| A1 | Seção 5.1 | Fig. 3 / 6.1 | `prompts/agente-1-guardiao-entregas.md` | `specs/tools-schema.json` (A1) | `tests/casos_a1.jsonl` + `avaliar.py` | `logs/A1/` |
| A3 | Seção 5.2 | Fig. 4 / 6.2 | `prompts/agente-2-voz-do-cliente.md` | `specs/tools-schema.json` (A3) | `tests/casos_a3.jsonl` + `avaliar.py` | `logs/A3/` |
| A5 | Seção 5.3 | Fig. 5 / 6.3 | `prompts/agente-3-retencao-recompra.md` | `specs/tools-schema.json` (A5) | `tests/casos_a5.jsonl` + `avaliar.py` | `logs/A5/` |
