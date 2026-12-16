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
