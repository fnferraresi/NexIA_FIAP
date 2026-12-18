# 06 · FinOps e observabilidade — A3 Voz do Cliente

Data: 18/12/2026 · Modelo: `claude-haiku-5-5` · Plataformas: Dify (testado) e n8n (próxima etapa)
Fontes dos números: pré-teste pela API (`logs/A3/preteste_v2_*.jsonl`), Test Runs do Dify
(`04_plano_testes_e_baseline.csv`), indicadores do dataset (`base_conhecimento/K7_indicadores_categoria.json`)
e preços públicos consultados em 18/12/2026 (seção 6).

## 1. Quanto custa uma avaliação

| Item | Medido | Valor |
|---|---|---|
| Tokens de entrada por classificação (prompt v2) | média de 9 chamadas pela API | 2.425 |
| Tokens de saída por classificação | média de 9 chamadas pela API | 541 |
| Custo do modelo por classificação (US$ 0,10 por M de entrada e US$ 0,50 por M de saída) | média / máximo | **US$ 0,00051 / 0,00058** |
| Tokens totais por execução no Dify (inclui o que a plataforma acrescenta) | 9 Test Runs com LLM | 2.589 a 3.941 |
| Custo conservador usado no planejamento | Dify, pior caso arredondado | **US$ 0,0006** |
| Reranqueador (cerca de 1.000 tokens por busca, a cerca de US$ 0,05 por M) | estimado | US$ 0,00005 |
| Comentário vazio (N3) ou entrada inválida (N2) | medido | **US$ 0**, sem chamada ao modelo |

**Custo unitário de planejamento: US$ 0,00065 por avaliação com texto**, ou cerca de **US$ 0,65 por mil**.
Para comparação, na bateria do A3 da Fase 2 o Opus 5.5 custou cerca de 35 vezes mais que o Haiku 5.5 por avaliação (US$ 0,048 contra US$ 0,0014)
(`relatorio/estimativa-custos-opus-vs-haiku.pdf`).

O modo conversa ainda não tem medição de tokens por pergunta. A estimativa de planejamento é de cerca de
US$ 0,001 por pergunta (mais contexto e resposta mais longa, com teto de 4.096 tokens de saída).

## 2. Cenários de volume (custo de modelo por mês)

No dataset, 99.173 avaliações em cerca de 23 meses dão **cerca de 4.300 avaliações por mês**, e só **41,7%**
têm comentário. As outras 58% são resolvidas pelo N3 sem chamar o modelo.

| Cenário | Avaliações por mês | Chegam ao modelo (41,7%) | Custo de modelo + reranqueador |
|---|---|---|---|
| Ritmo do dataset (2016–2018) | 4.300 | 1.800 | **US$ 1,17** |
| Cenário da Fase 2 | 10.000 | 4.170 | **US$ 2,71** |
| Escala de operação atual (hipótese) | 100.000 | 41.700 | **US$ 27,11** |
| Modo conversa: 20 analistas, 20 perguntas por dia, 22 dias | 8.800 perguntas | 8.800 | cerca de US$ 8,80 |

**Leitura:** nesses volumes, o custo do modelo é pequeno perto da plataforma e muito pequeno perto das horas
humanas. O que mais pesa no custo total são a assinatura da plataforma e o tempo de revisão humana nas filas
H1 e H2. Por isso, a métrica de FinOps mais importante é a **taxa de casos que vão para uma pessoa**, não o
preço do token.

## 3. Custo total de propriedade (TCO mensal, cenário de 10.000 avaliações)

| Componente | Opção Dify | Opção n8n | Observação |
|---|---|---|---|
| Modelo (Haiku 5.5) | US$ 2,71 | US$ 2,71 | Chave própria da Anthropic nas duas |
| Plataforma | Professional: US$ 59/mês | Pro: € 50/mês (anual), 10.000 execuções | O plano gratuito do Dify (5 apps, 50 documentos, 5.000 chamadas de API) serve só para o protótipo; o Starter do n8n (2.500 execuções) não cobre 10.000 avaliações |
| Embeddings e reranqueador | menos de US$ 1 | menos de US$ 1 | Busca em texto completo não usa embeddings |
| Hospedagem própria (alternativa) | servidor + manutenção | servidor + manutenção | As duas plataformas são de código aberto e podem rodar na nuvem da Olist, o que também ajuda na LGPD |
| Revisão humana (H1 + H2) | depende da taxa de encaminhamento | igual | Ver seção 5: é o maior custo variável |
| Manutenção da base e dos testes | horas de Qualidade/CX | igual | Curadoria do K3/K5/K6 e bateria de regressão a cada versão |

## 4. Travas de custo já construídas no fluxo

| Trava | Onde | Efeito |
|---|---|---|
| Comentário vazio não chama o modelo | N3 | 58% das avaliações saem a custo zero |
| Entrada inválida é rejeitada antes do modelo | N2 | Nenhum token gasto em lixo |
| `max_tokens` 2.048 (classificação) e 4.096 (conversa) | N5 e nós LLM do chat | Teto por chamada: US$ 0,001 de saída na classificação |
| Uma nova tentativa só em erro de API, depois fallback | N5 → F1 | Sem laço de tentativas; nada se perde |
| Até 4 chamadas de ferramenta por pergunta no chat | desenho da v2 com nó Agent | Evita consumo sem teto (OWASP LLM10) |
| Top K 6 trechos | N4 | Contexto limitado; cerca de 2.400 tokens de entrada |
| Modelo pequeno por padrão | todos os nós LLM | Haiku 5.5; troca de modelo só com bateria de regressão (`05`) |

## 5. Observabilidade: o que registrar em cada execução

Cada avaliação gera um registro com: `review_id`, `versao`, `rota` (registro, qualidade, crítico, pendente,
entrada rejeitada, sem texto), `causa_principal`, `confianca`, `critico`, `tentativa_de_instrucao`, fontes
citadas e fontes recuperadas, erros do N6, tokens de entrada e saída, latência por nó, decisão humana (tratar,
não é crítico, confirmar, corrigir, tempo esgotado) e o tempo até essa decisão. O texto guardado é sempre o
**mascarado** pelo N2. Nenhum dado pessoal vai para o log (I4).

**Onde isso fica hoje:**
- **Dify:** o *Tracing* de cada execução mostra tokens, tempo e status por nó. Os prints dos testes estão
  guardados com o id do caso. A aba *Logs* não estava disponível no plano usado. Para produção, o Dify
  permite ligar o rastreamento a ferramentas externas de observabilidade de LLM (menu *Monitoring*).
- **Bateria em Python:** um JSONL por execução em `logs/A1|A3|A5/`, com eventos de entrada, chamadas de
  ferramenta e saída final.
- **n8n:** histórico de execuções por workflow (a configurar na próxima etapa).

### Painel de indicadores e alertas

| Indicador | Como calcular | Meta ou alerta | Por quê |
|---|---|---|---|
| Custo por mil avaliações | soma de tokens × preço / volume | alerta se passar de US$ 1,00 | Mudança de prompt, de modelo ou de base aparece aqui primeiro |
| Latência p95 do N5 | percentil 95 do tempo do nó LLM | alerta acima de 15 s | Nos testes: 3,7 a 12,6 s |
| Taxa de fallback (F1) | execuções em "pendente" / execuções com LLM | alerta acima de 2% | Mede erro de API, JSON inválido e violações de invariante |
| Reprovações por I8 | erros "cita fonte que não veio da busca" / execuções | meta 0%; alerta acima de 1% | Caiu de 3 em 9 para 0 em 9 com o prompt v2 |
| Casos críticos tratados em 24 h | decisões no H1 em até 24 h / casos críticos | meta 100% | É o objetivo do agente |
| Taxa de H2 (baixa confiança) | casos na Qualidade / execuções com LLM | acompanhar a tendência | Alta demais = custo humano alto ou base fraca |
| Concordância no H2 | "confirmar" / (confirmar + corrigir) | alerta abaixo de 85% | Correções viram exemplos rotulados (K4) |
| Tentativas de instrução | execuções com `tentativa_de_instrucao` / total | alerta em pico semanal | Pode indicar ataque coordenado |
| Distribuição das causas | % por causa por semana × média histórica | alerta se uma causa variar mais de 50% | Detecta **drift** ou um problema real novo (padrão emergente do K5 §5) |
| Busca sem trechos | execuções com `n_trechos = 0` / total | acompanhar | Mostra lacuna na base ou falha do reranqueador (ver `05`, rodada 5) |

### Drift: como perceber que o agente piorou

1. **Bateria de regressão a cada mudança.** Os casos do `04` rodam de novo a cada versão de prompt, de base,
   de modelo ou de configuração da busca, e o P-C02 nunca pode piorar.
2. **Amostra semanal rotulada por uma pessoa.** 20 avaliações aleatórias por semana são classificadas por
   uma pessoa, e a concordância com o agente é acompanhada no tempo.
3. **Mudança de modelo é uma nova versão.** Se o fornecedor atualizar o modelo, a bateria roda antes da troca.

## 6. Preços consultados em 18/12/2026

| Item | Preço | Fonte |
|---|---|---|
| Claude Haiku 5.5 | US$ 0,10 por M de entrada e US$ 0,50 por M de saída (prompts até 100 mil tokens) | Documentação da API da Anthropic |
| Dify Cloud Sandbox | gratuito: 200 créditos de mensagem, 5 apps, 50 documentos, 5.000 chamadas de API por mês | [dify.ai/pricing](https://dify.ai/pricing) |
| Dify Cloud Professional | US$ 59/mês (US$ 590/ano): 5.000 créditos de mensagem por mês, 50 apps | [dify.ai/pricing](https://dify.ai/pricing) |
| n8n Cloud Starter | € 20/mês (anual): 2.500 execuções | [n8n.io/pricing](https://n8n.io/pricing) |
| n8n Cloud Pro | € 50/mês (anual): 10.000 execuções | [n8n.io/pricing](https://n8n.io/pricing) |
| Reranqueador Jina v2 multilíngue | cerca de US$ 0,05 por M de tokens (valor de agregadores; conferir no painel da Jina) | [getmaxim.ai](https://www.getmaxim.ai/bifrost/llm-cost-calculator/provider/jina_ai/model/jina-reranker-v2-base-multilingual) |

Os preços mudam: conferir nas páginas oficiais antes de qualquer orçamento.

## 7. Limitações deste documento

- O custo por avaliação vem de 9 chamadas de pré-teste e 9 Test Runs: é uma ordem de grandeza confiável, mas
  não uma média de produção.
- O volume de 100.000 avaliações por mês é uma hipótese para mostrar escala; o dataset público é uma amostra.
- O custo das horas humanas no H1 e no H2 depende da taxa de encaminhamento real, que só uma rodada com
  avaliações reais em volume vai medir.
- O modo conversa ainda não tem tokens medidos por pergunta.
