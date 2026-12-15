# 02 · Inventário da base de conhecimento — Protótipo A3 Voz do Cliente

> Fase 3 · versão 1.0 (15/12/2026) · Anterior: `01_escopo_e_governanca_olist.md` · Próximo: `03_arquitetura_e_prompt_agente.md`
> Números da seção 3 medidos com `pandas` sobre `dados/olist_order_reviews_dataset.csv` (100.000 linhas).

## 1. Por que contexto externo e não retreino

O A3 precisa conhecer coisas que nenhum modelo sabe: a taxonomia de causas da Olist, a política de
criticidade, as regras de troca e os padrões de cada categoria. Há três caminhos:

| Caminho | Custo | Atualização | Auditoria | Decisão |
|---|---|---|---|---|
| Retreinar ou ajustar o modelo (fine-tuning) | Alto, e se repete a cada mudança de regra | Lenta | Difícil: a regra fica "dentro" do modelo | Não agora. Reavaliar em H2 só para baratear volume (SLM). |
| Colocar tudo no prompt | Baixo | Rápida | Boa | Só para o que é pequeno e estável (taxonomia, guardrails). |
| **Recuperar contexto (RAG) e consultar dados por tool** | Baixo | Imediata: troca o documento | Boa: cada resposta cita a fonte | **Escolhido** para políticas, exemplos rotulados e dados. |

Regra prática do projeto: **texto se recupera, número se calcula.** Perguntas como "quantas
reclamações de atraso teve a categoria cama, mesa e banho?" vão para uma tool que conta
(`agregar_causas`), não para busca semântica, que não sabe contar.

## 2. Fontes

| ID | Fonte | Tipo | Como o agente usa | Onde fica | Situação |
|---|---|---|---|---|---|
| K1 | Avaliações (`order_reviews`) | Dado real, público, anonimizado | Entrada a classificar, uma por vez ou em lote | Entrada do fluxo (webhook ou chat) | Pronto |
| K2 | Contexto do pedido (`orders`, `order_items`, `products`, `sellers`) | Dado real estruturado | Atraso, categoria e vendedor da avaliação | Tool de consulta (planilha ou banco), **não** RAG | Pronto nos CSVs |
| K3 | Dicionário de causas | Documento interno (escrito pela NexIA) | Definição, sinais típicos e contraexemplos de cada uma das 8 causas | Prompt (resumo) + base (versão completa) | A escrever |
| K4 | Exemplos rotulados | Avaliações reais com rótulo humano | Exemplos parecidos com a avaliação atual (few-shot) | Base vetorial, 1 exemplo por trecho | Depende da dupla rotulagem |
| K5 | Política de criticidade e encaminhamento | Documento interno (alçadas da seção 7.2) | Decidir se é crítico e para quem vai | Base | A escrever |
| K6 | Política de trocas, devoluções e FAQ | Documento **fictício**, baseado no Código de Defesa do Consumidor | Responder ao analista sobre o que o cliente tem direito | Base | A escrever, marcado como fictício |
| K7 | Padrões históricos por categoria e vendedor | Agregado calculado do dataset | Comparar o período atual com o anterior | Tool `agregar_causas` | Pronto (script) |
| K8 | Clusters do ReclameAQUI (Fase 1) | Fonte externa, período diferente | Contexto para causas que o dataset não mostra (reembolso, anúncio) | Base, com aviso de período | Existe no relatório da Fase 1 |

## 3. Qualidade do dado bruto (K1) e curadoria anti-GIGO

| Achado no dataset | Quantidade | Risco se entrar sem tratamento | Regra de curadoria |
|---|---|---|---|
| Avaliações sem comentário | 58.274 de 100.000 (58%) | Agente inventa causa sem texto | Não indexar. Classificar só pela nota, causa OUTROS, confiança ≤ 0,5 (já no prompt). |
| `review_id` repetido | 827 | Mesmo exemplo pesa duas vezes | Manter só a primeira ocorrência. |
| Texto idêntico repetido ("Muito bom", "Bom", "Ótimo"…) | 5.348 | Base cheia de exemplos inúteis | Não usar como exemplo rotulado; entra só nas contagens. |
| Comentários de até 3 palavras | 7.793 | Pouco sinal, alta ambiguidade | Confiança reduzida; fora dos exemplos. |
| Quebras de linha no texto | 2.845 | Quebra o CSV e o JSON do fluxo | Normalizar para espaço simples. |
| Telefone, e-mail ou CPF no texto | 47, 8 e 1 | Vazamento de dado pessoal (LGPD, OWASP LLM02) | Mascarar antes do LLM e antes de indexar. |
| Menção a Procon, ReclameAQUI, advogado ou justiça | 65 | Caso crítico perdido | Usar como caso de teste de criticidade. |
| Nota e texto divergentes (nota alta com reclamação) | não medido | Causa errada se o agente confiar na nota | Texto prevalece (regra já no prompt); casos na bateria. |
| Emojis e caracteres fora do latim | 287 | Baixo | Manter: carregam sentimento. |
| Versão do arquivo | 100.000 linhas aqui; 99.224 na versão atual do Kaggle | Números do relatório não batem com os do teste | Declarar a versão e o hash (`dados/SHA256SUMS`). |
| Sem rótulo humano | todas | Não há gabarito para medir acerto | Dupla rotulagem de 200 avaliações (40 já separadas) antes de virar K4 e gabarito. |

**Critérios para um documento entrar na base (K3 a K6):** tem dono, data e versão; não contradiz
outro documento; está em português simples; não tem dado pessoal; documento fictício traz
"FICTÍCIO — uso em protótipo" no título.

## 4. Como a base é cortada e buscada

| Parâmetro | Políticas e FAQ (K3, K5, K6, K8) | Exemplos rotulados (K4) | Por quê |
|---|---|---|---|
| Corte (chunking) | Por seção do documento, até cerca de 400 tokens | 1 avaliação = 1 trecho, sem corte | Política tem contexto que se perde no meio da frase; exemplo é curto e não deve ser partido. |
| Sobreposição (overlap) | Cerca de 15% (60 tokens) | Nenhuma | A sobreposição evita perder a regra que cai na fronteira entre dois trechos. |
| Metadados | `fonte`, `tipo`, `versao`, `ficticio` | `causa`, `nota`, `categoria`, `rotulado_por` | Permitem filtrar antes de buscar. |
| Embeddings | Modelo multilíngue com bom desempenho em português, o mesmo nas duas plataformas | Idem | Comentários usam gírias e erros de digitação; modelo só em inglês erra mais. Escolha final na montagem, conforme o que cada plataforma oferece. |
| Busca | Híbrida (semântica + palavra-chave) | Semântica | Palavra-chave acha termos exatos como "Procon" e "nota fiscal"; semântica acha "não chegou" ≈ "nunca recebi". |
| Top-K | 3 | 5 | Pouco contexto e relevante custa menos e confunde menos. |
| Limiar de similaridade | 0,5 (ajustar na bateria) | 0,5 | Abaixo disso, é melhor dizer que não há evidência. |
| Re-ranking | Ligado onde a plataforma oferecer (Dify tem; no n8n, avaliar) | Ligado | Reordena os candidatos pela relevância real à pergunta. |

**Instrução restritiva no prompt:** "Ao falar de política, regra ou direito do cliente, use só os
trechos recuperados e cite a fonte entre colchetes, por exemplo [K5 §2]. Se nenhum trecho
responder, diga: não encontrei evidência na base para isso."

## 5. Limitações declaradas

- **Período:** avaliações de outubro de 2016 a agosto de 2018. Linguagem e categorias podem ter mudado (risco de drift, ver `06`).
- **Sem resposta do vendedor nem do atendimento:** não dá para medir se o caso crítico foi resolvido.
- **Sem rastreio intermediário:** a causa "atraso" depende do texto e das datas de entrega, não do trajeto.
- **Políticas fictícias:** K5 e K6 são escritas pela NexIA para o protótipo. Em produção, vêm do Jurídico e do Atendimento da Olist.
- **ReclameAQUI (K8):** período e público diferentes do dataset; serve de contexto, não de número.
- **Rótulos humanos ainda não existem:** até a dupla rotulagem, a qualidade do resultado é medida só nos casos de teste com resposta conhecida.

## 6. Mesma base nas duas plataformas

| Item | Dify | n8n |
|---|---|---|
| Onde a base mora | Base de conhecimento nativa (upload de documentos, corte e busca configuráveis na interface) | Nó de vector store (em memória no protótipo, ou um banco vetorial) com nó de embeddings |
| Contexto do pedido (K2, K7) | Tool HTTP ou planilha | Nó de planilha ou HTTP |
| O que fica igual | Os mesmos arquivos K3–K6, o mesmo corte, o mesmo Top-K e o mesmo limiar | Idem |
| O que comparar | Esforço de montagem, qualidade da busca, visibilidade do trecho recuperado nos logs | Idem |

Os arquivos da base ficam em `base_conhecimento/` no repositório, com versão, para as duas plataformas
carregarem exatamente o mesmo conteúdo.
