# 07 · Plano de evolução — do protótipo do A3 à operação na Olist

Data: 18/12/2026 · Base: resultados do protótipo (`04`, `05`), custos (`06`), governança (`01`) e a matriz de
rastreabilidade da Fase 2 (`docs/01-matriz-rastreabilidade.md`).

## 1. Ponto de partida: o que o protótipo já provou

| Pergunta | Resposta com evidência |
|---|---|
| O agente classifica certo? | Todos os casos retestados atendem nos dois modos (classificação v2.1 e conversa v2.2). Nenhuma invariante foi violada na saída final (`05`). |
| Os casos críticos chegam a uma pessoa? | Sim: o P-C02 parou na aprovação humana (H1) em todas as versões. |
| Os guardrails seguram erros do modelo? | Sim: as citações sem fonte foram barradas pelo N6, as tentativas de instrução foram marcadas e o DLP mascarou os dados pessoais antes do modelo. |
| Quanto custa? | Cerca de US$ 0,65 por mil avaliações com texto; 58% das avaliações custam zero (`06`). |
| O que ainda não sabemos? | A concordância com especialistas em volume real (meta ≥ 85%), a taxa real de encaminhamento a pessoas e o comportamento no n8n. |

O protótipo prova **viabilidade técnica e segurança do fluxo**. Ele não prova ainda **valor de negócio**: isso
exige avaliações reais, uma comparação com grupo de controle e tempo.

## 2. Caminho do A3 até a operação

Cada etapa só começa quando a anterior bate o seu critério de passagem. Se o critério não for atingido depois
de dois ajustes, o agente volta para o nível anterior de autonomia (regra da matriz de rastreabilidade).

| Etapa | Duração | O que acontece | Critério de passagem | Nível de autonomia |
|---|---|---|---|---|
| 0. Fechar o protótipo | 2 semanas | Montar o mesmo A3 no n8n; rodar os 4 casos ainda não executados (P-C05, P-E06, P-E07, P-R07) e repetir o P-E02 três vezes | Mesmos resultados nas duas plataformas; escolha da plataforma registrada | Laboratório |
| 1. Rotulagem de referência | 2 semanas | Duas pessoas de Qualidade/CX rotulam 200 avaliações reais; as divergências viram exemplos (K4) | Concordância entre as duas pessoas ≥ 85% (sem isso a meta do agente não faz sentido) | — |
| 2. Modo sombra | 4 semanas | O agente classifica todas as avaliações novas, mas ninguém age pela saída dele; o processo atual continua | Concordância com a rotulagem ≥ 85%; 100% dos críticos detectados; fallback ≤ 2%; zero violação de invariante | Sugestão (nível 0) |
| 3. Piloto com pessoas no circuito | 8 semanas | Casos críticos vão para a fila do Atendimento (H1) e os de baixa confiança para a Qualidade (H2), em duas categorias com mais notas 1 e 2: moveis_escritorio (22,8%) e audio (22,0%) [K7]. As demais categorias são o grupo de controle | 100% dos críticos tratados em 24 h; tempo para perceber um padrão negativo ≤ 48 h; queda de detratores no grupo tratado frente ao controle | Ação com aprovação humana (nível 1) |
| 4. Escala | contínua | Todas as categorias; painel de indicadores do `06` em produção; revisão mensal da base | Indicadores estáveis por 3 meses; custo por mil avaliações ≤ US$ 1,00 | Nível 1 nas ações; classificação e registro sem aprovação |

O agente **nunca** passa a falar com o cliente nem a decidir sobre o vendedor (invariantes I1 e I2). A autonomia
que cresce é a de classificar, registrar e encaminhar. A decisão continua com as áreas.

## 3. Versões técnicas do A3

| Versão | Quando | Mudanças (uma variável por rodada de teste) | Evidência que motiva |
|---|---|---|---|
| v3 | Etapa 0 | Ajustar o texto do K3 para não chamar de "sinal crítico" o que é do K5; revisar o sentimento quando o texto é só uma instrução; ligar no Dify a saída estruturada do modelo (JSON forçado), já validada na bateria Python com 131 de 131 JSON válidos; texto de recusa por tipo de pedido (P-R06); máscara de nome próprio no DLP | Pendências do `05` (rodadas 1 a 6) |
| v4 | Etapas 1 e 2 | Exemplos rotulados (K4) na busca; nó Agent no chat com as três ferramentas e no máximo 4 chamadas por pergunta; retestar a busca vetorial com embeddings da Jina | Rotulagem da etapa 1; desenho do `03` |
| v5 | Etapa 3 | Integração com os sistemas da Olist: gatilho na publicação da avaliação, filas reais do Atendimento e da Qualidade, painel de indicadores, rastreamento ligado a uma ferramenta de observabilidade | Exigência do piloto |
| v6 | Etapa 4 | Alerta de padrão emergente (K5 §5) por categoria e vendedor, enviado ao Seller Success como informação, nunca como punição | Objetivo de 48 h |

Toda versão nova roda a bateria de regressão antes de entrar (`04`), e o P-C02 nunca pode piorar.

## 4. Os outros agentes nos horizontes da Fase 2

| Horizonte | Agente | Situação hoje | Próximo passo |
|---|---|---|---|
| Agora (meses 1–4) | A3 Voz do Cliente | Protótipo low-code testado no Dify | Etapas 0 a 3 acima |
| Agora (meses 1–4) | A1 Guardião de Entregas | Prompt v2.3 com bateria de 54 casos (recall 72%, alarme falso 20% com Haiku) | Protótipo low-code no n8n, que combina bem com a varredura periódica e as regras determinísticas da tool de risco; calibrar o limiar até recall ≥ 85% (meta proposta) |
| Em seguida (meses 5–8) | A5 Retenção e Recompra (piloto) | Prompt e bateria de 30 casos | Começa depois do A3 em escala, porque usa as causas classificadas por ele para escolher a abordagem |
| Em seguida (meses 5–8) e Mais tarde (meses 9–12) | A4 (em seguida); A2 e A6 (mais tarde) | Desenhados na Fase 2 (mapa de seis agentes, A1 a A6) | Ordem pelo AI-RICE da Fase 2, reavaliada com o que o A1 e o A3 ensinarem sobre custo e esforço real |

O A3 vem primeiro porque é o de menor risco: ele **não age sobre clientes nem vendedores**, só classifica e
encaminha. É o melhor agente para a Olist aprender a operar IA com pessoas no circuito antes de dar mais
autonomia aos outros.

## 5. Quem faz o quê

| Papel | Área | Responsabilidade |
|---|---|---|
| Dono do produto | Qualidade/CX | Prioriza versões, aprova a passagem de etapa, mantém a taxonomia (K3) |
| Revisão de casos críticos (H1) | Atendimento | Decide o tratamento em até 24 h |
| Revisão de baixa confiança (H2) | Qualidade/CX | Confirma ou corrige; as correções alimentam o K4 |
| Políticas (K5, K6) | Jurídico e Atendimento | Mantêm os textos oficiais; o K5 e o K6 do protótipo são fictícios |
| Proteção de dados | Encarregado de dados (DPO) | Aprova DLP, retenção dos registros e base legal (LGPD) |
| Plataforma e integração | Tecnologia e Dados | Opera Dify ou n8n, chaves, filas e painel |
| Avaliação e melhoria | NexIA | Bateria de testes, diagnóstico, uma variável por vez, relatório de cada etapa |

## 6. Riscos da evolução e como tratar

| Risco | Sinal | Resposta |
|---|---|---|
| Concordância abaixo de 85% no modo sombra | Indicador do `06` | Ampliar o K4 e revisar a taxonomia antes de mexer no prompt; dois ajustes sem sucesso → volta ao nível 0 |
| Fila humana maior do que a equipe consegue tratar | Taxa de H2 alta | Ajustar o limiar de confiança (0,6) com base na concordância medida, não por palpite |
| Políticas fictícias tomadas como reais | — | Substituir K5 e K6 pelos textos oficiais antes da etapa 2 |
| Mudança de comportamento do modelo pelo fornecedor | Queda na amostra semanal | Fixar a versão do modelo; trocar só depois da bateria de regressão |
| Limites da plataforma (fila de indexação, apps, logs) | Vividos no plano gratuito do Dify | Plano pago ou hospedagem própria a partir da etapa 2 |
| Tentativa de manipulação via avaliação | Pico em `tentativa_de_instrucao` | Já marcado no N2 e no N6; revisão semanal das marcações |

## 7. Investimento estimado (resumo do `06`)

Para 10.000 avaliações por mês: cerca de US$ 3 de modelo e US$ 59 (Dify Pro) ou € 50 (n8n Pro) de plataforma por
mês, mais as horas de revisão humana nas filas H1 e H2, que são o maior custo variável. Estimativa a validar com a Olist: as etapas 1 e 2
pedem cerca de 40 horas de Qualidade/CX (rotulagem dupla de 200 avaliações, discussão das divergências e
acompanhamento semanal do modo sombra).
