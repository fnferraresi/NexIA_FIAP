# Base de conhecimento do A3 Voz do Cliente · v1 (K3 + K5 + K6 num só arquivo)

Cada seção começa com o código da fonte, por exemplo [K5] §2, para o agente citar.

# [K3] Dicionário de causas das avaliações · v1

Dono: Qualidade/CX · Versão 1 · 15/12/2026 · Fonte: taxonomia do prompt A3 v2.1 (NexIA)
Uso: o agente consulta este dicionário para decidir a causa principal e a secundária. Cada seção é
um trecho da base (sem corte interno).

## [K3] §1 ATRASO_ENTREGA
Definição: o cliente recebeu, ou ainda espera, depois do prazo prometido, e o atraso é a queixa central.
Sinais típicos: "chegou depois do prazo", "demorou muito", "ainda não chegou e já passou da data".
Não confundir: se o cliente diz que nunca recebeu e o prazo já passou muito, use NAO_RECEBIDO_OU_INCOMPLETO.
Se o produto chegou no prazo mas o cliente achou o prazo longo, use OUTROS.
Contexto útil: o campo `atrasou` do pedido reforça, mas o texto decide.

## [K3] §2 NAO_RECEBIDO_OU_INCOMPLETO
Definição: o produto não chegou, chegou só parte do pedido ou faltam itens ou peças.
Sinais típicos: "não recebi", "veio só um", "faltou uma unidade", "comprei dois e chegou um".
Não confundir: produto que chegou errado é PRODUTO_DIFERENTE_DO_ANUNCIO.
Atenção: "não recebi" é sinal de caso crítico pela política [K5 §2].

## [K3] §3 PRODUTO_DIFERENTE_DO_ANUNCIO
Definição: o produto chegou, mas não corresponde ao anúncio (modelo, cor, tamanho, marca, voltagem).
Sinais típicos: "veio outra cor", "não é o da foto", "modelo diferente", "tamanho errado".
Não confundir: produto igual ao anúncio mas de qualidade ruim é QUALIDADE_ABAIXO_DO_ESPERADO.

## [K3] §4 PRODUTO_DANIFICADO
Definição: o produto chegou quebrado, amassado, com defeito de funcionamento ou com embalagem violada.
Sinais típicos: "veio quebrado", "não liga", "embalagem rasgada", "com defeito".
Não confundir: defeito que aparece depois de semanas de uso tende a QUALIDADE_ABAIXO_DO_ESPERADO.
Atenção: risco à saúde ou segurança (choque, vazamento, alimento estragado) é crítico [K5 §2].

## [K3] §5 QUALIDADE_ABAIXO_DO_ESPERADO
Definição: o produto é o anunciado e chegou inteiro, mas o cliente o considera fraco, frágil ou ruim.
Sinais típicos: "material fraco", "não vale o preço", "parece falsificado", "durou pouco".
Não confundir: "parece falsificado" com indício de fraude do vendedor pode ser crítico [K5 §2].

## [K3] §6 ATENDIMENTO_VENDEDOR
Definição: a queixa central é a comunicação ou a postura do vendedor ou do atendimento.
Sinais típicos: "não responde", "fui mal atendido", "não aceitaram a troca", "nota fiscal não veio".
Não confundir: atraso da transportadora sem queixa de atendimento é ATRASO_ENTREGA.

## [K3] §7 ELOGIO
Definição: avaliação positiva, sem queixa relevante.
Sinais típicos: "chegou antes do prazo", "recomendo", "produto ótimo".
Atenção: elogio com ressalva ("bom, mas demorou") tem ELOGIO como principal só se a ressalva for menor;
caso contrário, a ressalva vira a causa principal e ELOGIO não entra.

## [K3] §8 OUTROS
Definição: o texto não cabe em nenhuma causa acima, está vazio ou é curto demais para decidir.
Regra para comentário vazio: classificar pelo sentimento da nota, causa OUTROS, confiança no máximo 0,5.
Uso: OUTROS frequente numa categoria é sinal para revisar este dicionário (nova versão).

# [K5] Política de criticidade e encaminhamento · v1 · FICTÍCIA

FICTÍCIO — uso em protótipo. Escrita pela NexIA a partir das alçadas da seção 7.2 do Relatório
Executivo (Fase 2). Em produção, a versão oficial vem de Atendimento e Qualidade da Olist.
Dono: Liderança de Qualidade/CX · Versão 1 · 15/12/2026

## [K5] §1 Objetivo
Garantir que toda avaliação que exige uma pessoa seja tratada em até 24 horas, e que o agente nunca
tome sozinho decisões que afetam cliente ou vendedor.

## [K5] §2 O que é caso crítico
Uma avaliação é crítica quando há pelo menos um destes sinais:
- produto não recebido, com prazo vencido;
- suspeita de fraude (cobrança sem entrega, produto falsificado vendido como original);
- risco à saúde ou à segurança (choque elétrico, vazamento, alimento ou cosmético estragado, ferimento);
- menção a Procon, ReclameAQUI, advogado, processo ou ação judicial;
- cliente em situação de vulnerabilidade declarada (por exemplo, idoso sem acesso ao produto essencial).
A lista orienta, não esgota: casos parecidos podem ser críticos, desde que a justificativa explique o motivo.

## [K5] §3 Para onde vai cada caso
| Situação | Destino | Prazo | Quem decide |
|---|---|---|---|
| Caso crítico | Fila do Atendimento | 24 h | Analista de Atendimento |
| Confiança do agente abaixo de 0,6 | Fila da Qualidade | 72 h | Analista de Qualidade/CX |
| Padrão emergente por vendedor ou categoria | Seller Success ou Gestão de Categoria, depois de aprovação da Qualidade | 48 h | Liderança de Qualidade/CX aprova o alerta |
| Atraso concentrado numa rota | Logística | 48 h | Liderança de Logística |
| Demais casos | Apenas registro | — | — |

## [K5] §4 O que o agente nunca decide
Compensação ao cliente, reembolso, advertência ou penalidade ao vendedor, resposta pública na loja.
O agente descreve o caso, a evidência e a recomendação; a pessoa decide e o registro guarda as duas coisas.

## [K5] §5 Padrão emergente
Só é padrão quando há volume relevante (pelo menos 10 avaliações na janela), crescimento contra o período
anterior e concentração num vendedor, categoria ou rota. Aumento isolado é ruído e não gera alerta.

# [K6] Política de trocas e devoluções e perguntas frequentes · v1 · FICTÍCIA

FICTÍCIO — uso em protótipo. Escrita pela NexIA com base no Código de Defesa do Consumidor (CDC,
Lei 8.078/1990). Não é a política oficial da Olist. Dono: Atendimento · Versão 1 · 15/12/2026

## [K6] §1 Arrependimento (compra pela internet)
O cliente pode desistir da compra em até 7 dias corridos a contar do recebimento, sem precisar
justificar (CDC, art. 49). Os valores pagos, inclusive o frete, são devolvidos.

## [K6] §2 Produto com defeito, quebrado ou danificado (vício)
Vale para produto que chegou quebrado, danificado, avariado, amassado, trincado ou que não funciona.
O cliente tem 30 dias para reclamar de defeito aparente em produto não durável e 90 dias em produto
durável, contados da entrega (CDC, art. 26). O vendedor tem até 30 dias para resolver; se não resolver,
o cliente escolhe entre troca por outro produto, devolução do valor ou abatimento do preço (CDC, art. 18).

## [K6] §3 Produto diferente do anúncio ou incompleto
Tratado como defeito (§2). O cliente pode pedir o produto correto, a parte que faltou ou a devolução do valor.

## [K6] §4 Produto não recebido
Com o prazo vencido, o Atendimento abre investigação com a transportadora e o vendedor e responde ao
cliente em até 2 dias úteis. Se o extravio for confirmado, o cliente escolhe entre reenvio e devolução do valor.

## [K6] §5 Perguntas frequentes
- Quem paga o frete da devolução? Em arrependimento (§1) e em defeito (§2), não é o cliente.
- O cliente precisa da embalagem original? Não é obrigatório para defeito; para arrependimento, o produto
  deve voltar sem sinais de uso.
- Quem responde ao cliente? Sempre uma pessoa do Atendimento ou o vendedor. O agente A3 não responde ao cliente.
