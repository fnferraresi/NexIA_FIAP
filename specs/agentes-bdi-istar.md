# Especificação cognitiva dos agentes — BDI, iStar e topologia

> Rascunho inicial para a Fase 3, derivado do Relatório Executivo Fase 2 (A1, A3, A5).

## 1. Topologia multiagente

**Escolha: grafo de estado orquestrado (LangGraph), com supervisor hierárquico leve e varreduras
determinísticas em workflow (n8n).**

| Opção | Por que sim / por que não |
|---|---|
| Workflow linear (n8n) | Usado só para o que é regra: varredura de 6 h, cálculo de percentis, opt-in. Barato e auditável. |
| Graph (LangGraph) | **Escolhido para o raciocínio dos agentes**: há ciclos (A1 reavalia o pedido a cada evento; A3 reclassifica após revisão humana) e pontos de interrupção para HITL (`interrupt_before`). |
| Hierárquica (supervisor) | O orquestrador da Fig. 6 atua como supervisor: roteia eventos, aplica o limite global de contato e grava a trilha de auditoria. Centraliza governança. |
| Swarm | Descartado: agentes negociando livremente com o cliente dificultam auditoria e alçadas. |
| A2A | Não necessário em H1 (todos os agentes são internos). Em H3, publicar `.well-known/agent.json` se A4 for exposto a sistemas de vendedores. |

**Design de mecanismo entre agentes:** A1 e A5 competem pelo mesmo recurso (atenção do cliente).
Regra do orquestrador: aviso operacional tem prioridade e bloqueia mensagem comercial por 15 dias.

## 2. Ciclo Percepção → Raciocínio → Ação

| | A1 Guardião de Entregas | A3 Voz do Cliente | A5 Retenção e Recompra |
|---|---|---|---|
| **Percepção** | Evento de rastreio ou varredura que sinalizou desvio; Gateway valida schema e remove PII desnecessária | Nova avaliação; Gateway aplica DLP, delimita o comentário como dado não confiável e filtra padrões de injeção (REGEX) | Cliente entra na janela de recompra; só passa se `verificar_elegibilidade_contato` = true |
| **Raciocínio** | Interpreta o rastreio, pondera sinais (percentil, horas parado, histórico do cliente), decide a ação e se é caso sensível | Classifica causa-raiz, avalia criticidade, decide se o caso integra um padrão emergente | Lê histórico e sinais de A1/A3, escolhe abordagem, categorias e mensagem; decide se precisa pedir cupom |
| **Ação** | `enviar_aviso_cliente`, `abrir_chamado_transportadora`, `registrar_fila_logistica`, `solicitar_aprovacao_humana` | `encaminhar_caso_critico`, `agregar_causas`, `emitir_alerta_padrao`, `registrar_classificacao` | `enviar_mensagem_crm`, `solicitar_aprovacao_cupom`, `registrar_grupo_controle` |
| **Motor** | LLM de uso geral (redação + raciocínio leve); regras numéricas em tool | LLM para classificação; avaliar SLM ajustado em H2 pelo custo de volume | LLM para redação/escolha; propensão em Narrow AI (scikit-learn, RFM/regressão) a partir de H2 |

## 3. Modelagem BDI

### A1 · Guardião de Entregas
- **Crenças (Beliefs):** status e eventos de rastreio do pedido; P75/P90 da rota; prazo prometido; valor; contatos anteriores; política de templates; último aviso enviado.
- **Desejos (Desires):** nenhum cliente descobre um atraso sozinho; nota dos atrasados ≥ 3,2 no piloto; zero promessas fora da política; não gerar alarme falso.
- **Intenções (Intentions):** monitorar → avisar com nova previsão → abrir chamado → priorizar a fila → escalar o caso sensível → registrar o desfecho para o A5.

### A3 · Voz do Cliente
- **Crenças:** texto e nota da avaliação; dicionário de causas aprovado; histórico do vendedor e da categoria; atraso do pedido.
- **Desejos:** 100% das avaliações classificadas; caso crítico tratado em até 24 h; padrão negativo detectado em até 48 h; nunca falar publicamente pela Olist.
- **Intenções:** classificar → extrair evidência → encaminhar o crítico → agregar → alertar o padrão → resumo semanal com três ações.

### A5 · Retenção e Recompra
- **Crenças:** opt-in; histórico de compras e notas; sinais de A1 e A3; propensão; ofertas vigentes; mapa de afinidade.
- **Desejos:** recompra de 4,5% no piloto; descadastro < 0,5%; zero ofertas a cliente insatisfeito.
- **Intenções:** verificar elegibilidade → recuperar quem teve problema → sugerir para quem tem propensão → pedir cupom quando faltar oferta → registrar grupo de controle.

## 4. Modelo iStar (dependências)

Atores: Cliente, Analista de Logística, Atendimento, Qualidade/CX, Seller Success, CRM, Transportadora, Orquestrador, A1, A3, A5.

| Dependente (depender) | Dependum | Tipo | Dependee |
|---|---|---|---|
| Cliente | Saber do atraso antes de perguntar | Objetivo | A1 |
| A1 | Eventos de rastreio atualizados | Recurso | Transportadora |
| A1 | Decisão de compensação/reenvio | Tarefa | Analista de Logística |
| Atendimento | Caso crítico com contexto pronto | Recurso | A3 |
| Seller Success | Evidência de padrão por vendedor | Recurso | A3 |
| A5 | Sinal de atraso do último pedido | Recurso | A1 |
| A5 | Causa de reclamação aberta | Recurso | A3 |
| A5 | Aprovação de cupom dentro do teto | Tarefa | CRM |
| Orquestrador | Toda ação registrada para auditoria | Qualidade (softgoal) | A1, A3, A5 |
| Diretoria | Decisões auditáveis e sem viés regional | Qualidade (softgoal) | Comitê de IA |

> Exportar como `diagrams/istar-dependencias-agentes.png` (piStar ou Draw.io).

## 5. Memória

| Camada | A1 | A3 | A5 |
|---|---|---|---|
| **Context** (janela ativa) | Pedido atual + resultado das tools | Uma avaliação (ou lote de até 50) | Perfil do cliente + ofertas vigentes |
| **Session** (episódica) | Histórico de avisos do pedido (evita repetir em 72 h) | Revisões humanas da semana | Contatos dos últimos 15 dias |
| **State** (semântica/procedural) | Base de rotas e percentis (SQL) | Dicionário de causas + exemplos rotulados (RAG vetorial para few-shot) | Mapa de afinidade e políticas comerciais (Hybrid RAG) |
| **Estratégia** | Sliding window por pedido | Resumo percentual para o resumo semanal | Resumo do histórico de contatos |
