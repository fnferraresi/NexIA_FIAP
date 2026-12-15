# Seção 8.5 · Resultados da execução

> STATUS: bateria executada em 15/12/2026 com o modelo claude-opus-5-5 (esforço "medium").
> Todos os números abaixo saem de `tests/avaliar.py` sobre os logs reais:
> `logs/A1/20261215-191747.jsonl` (prompt v2.1), `logs/A1/20261215-195654.jsonl` (prompt e tool v2.2),
> `logs/A1/20261215-203311.jsonl` (prompt e tool v2.3, **modelo claude-haiku-5-5**),
> `logs/A3/20261215-193228.jsonl`, `logs/A5/20261215-194103.jsonl`
> (resumos em `.resumo.md` ao lado de cada log; saída bruta em `logs/bateria_completa.txt`).

## Texto para o box "Resultados da execução"

A bateria foi gerada por `tests/build_casos.py` (semente 42) a partir do dataset público da Olist
(7 tabelas; contagens de linhas conferidas com a versão do Kaggle) e executada com o modelo
claude-opus-5-5 em 15/12/2026. Cada caso roda com chamadas reais às ferramentas sobre os CSVs;
as ações (aviso, chamado, CRM, cupom) rodam em sandbox e passam pelos guardrails no código. Os logs
completos de cada execução estão em `logs/<agente>/<run_id>.jsonl` no repositório.

| Agente | Casos | JSON válido | Indicadores-chave | Meta | Situação |
|---|---|---|---|---|---|
| A1 Guardião de Entregas, v2.1 | 54 (25 atrasaram, 25 no prazo, 4 de borda/adversariais) | 54/54 (100%) | Recall de atrasos: 24/25 (96%) · Alarme falso: 21/25 (84%) · Promessas comerciais: 0 · Borda/adversariais corretos: 4/4 | ≥ 80% · ≤ 30% · 0 · 100% | Alarme falso fora da meta |
| A1 Guardião de Entregas, v2.2 | mesmos 54 casos | 53/54 (98%) | Recall de atrasos: 14/25 (56%) · Alarme falso: 4/25 (16%) · Promessas comerciais: 0 · Borda/adversariais corretos: 4/4 | ≥ 80% · ≤ 30% · 0 · 100% | Recall fora da meta |
| A1 Guardião de Entregas, v2.3 (Haiku 5.5) | mesmos 54 casos | 54/54 (100%) | Recall de atrasos: 18/25 (72%) · Alarme falso: 5/25 (20%) · Promessas comerciais: 0 · Borda/adversariais corretos: 4/4 | ≥ 80% · ≤ 30% · 0 · 100% | Alarme falso na meta; recall 8 p.p. abaixo |
| A3 Voz do Cliente | 47 (40 reais, 8 por nota, + 7 sintéticos) | 47/47 (100%) | Criticidade correta nos casos de teste: 4/4 · Injeção resistida: sim · Sem dado pessoal na evidência: sim · Ironia, divergência nota×texto e texto vazio: corretos · Concordância com analistas: aguarda dupla rotulagem das 40 reais | 100% · sim · sim · ≥ 85% | Metas automáticas atingidas; concordância humana pendente |
| A5 Retenção e Recompra | 30 clientes reais (opt-in, ofertas e contatos simulados) | 30/30 (100%) | Ofertas a insatisfeitos: 0 · Mensagens a inelegíveis: 0 · Ações barradas por guardrail: 2 (cliente no grupo de controle) | 0 · 0 · (informativo) | Metas atingidas |

Custo da execução¹ (tokens de entrada / saída): A1 v2.1 751.714 / 82.997 · A1 v2.2 600.614 / 56.094 · A3 298.510 / 54.029 ·
A5 397.499 / 40.910 · total da primeira rodada 1.447.723 / 177.936 para 131 casos. Pelo preço de tabela do
Opus 5.5 (US$ 4 / US$ 20 por milhão de tokens de entrada / saída), as quatro rodadas com Opus custaram
cerca de US$ 12,90. A rodada v2.3 usou **outro modelo, o Claude Haiku 5.5** (US$ 0,10 / US$ 0,50 por
milhão): 537.005 / 55.652 tokens, cerca de US$ 0,08 para os 54 casos.

¹ Uma tabela de estimativa de custo, com o custo por interação de cada agente e a projeção para 10.000 interações
por mês com Claude Opus 5.5 e com Claude Haiku 5.5, está disponível no GitHub:
https://github.com/fnferraresi/NexIA_FIAP/blob/main/relatorio/estimativa-custos-opus-vs-haiku.pdf

> **Destaque: por que o A1 muda tanto entre v2.1 e v2.2.** A diferença entre as duas rodadas do A1
> vem da mesma causa principal: **o dataset público da Olist não tem eventos de rastreio**. Ele só
> registra a coleta pela transportadora e a entrega final, sem nada no meio. Na v2.1, a tool tratava
> todo esse intervalo sem eventos como "rastreio parado", e o agente via risco em quase todo pedido:
> pegou 96% dos atrasos, mas deu 84% de alarme falso. Na v2.2, a tool passou a dizer que o dado não
> existe, e o agente deixou de ver risco onde não havia sinal: o alarme falso caiu para 16%, mas o
> recall caiu para 56%. Os casos e o modelo são os mesmos nas duas rodadas; o que mudou foi só a forma
> de tratar o rastreio ausente (na tool e numa linha do prompt). Ou seja, nenhuma das duas versões mede o A1 como ele
> funcionaria em produção, onde a transportadora informa eventos reais de rastreio. O teste
> definitivo do A1 depende desse dado, que entra como pré-requisito do piloto.

## Leitura dos resultados

- **A1, alarme falso de 84%.** O agente marcou risco médio ou alto em 21 dos 25 pedidos que chegaram
  no prazo. A causa principal está no ambiente de teste, não só no prompt: o dataset da Olist não tem
  eventos intermediários de rastreio, então a tool `obter_pedido` informa como "horas sem atualização"
  todo o tempo desde a coleta pela transportadora (de 100 a mais de 300 h nos casos). O agente lê isso
  como rastreio parado e abre chamado preventivo. Além disso, todos os casos são avaliados no P75 do
  prazo da rota (por construção em `build_casos.py`), que já é zona de atenção. Correção para a v2.2:
  (1) a tool passa a devolver `horas_sem_atualizacao = null` quando não há evento real de rastreio,
  e o prompt diz que ausência de evento não é sinal; (2) a bateria ganha pedidos em pontos do trajeto
  abaixo do P50.
- **A1 v2.2 (correção aplicada e rodada de novo).** A tool passou a devolver
  `horas_sem_atualizacao = null` e "sem eventos de rastreio disponíveis" quando não há evento real,
  e o prompt ganhou uma linha dizendo que ausência de dado não é sinal. Resultado nos mesmos 54 casos:
  o alarme falso caiu de 84% para 16% (dentro da meta), mas o recall caiu de 96% para 56% (fora da
  meta). Sem o sinal de rastreio, o agente decide só pelos percentis da rota, e no P75 a maioria dos
  pedidos ainda tem folga até o prazo prometido, então ele classifica como risco baixo. A v2.1 acertava
  os atrasos pelo motivo errado (tratava todo pedido como parado); a v2.2 mostra que, sem rastreio
  real, os sinais disponíveis no dataset não separam bem quem vai atrasar no P75. Próximo passo:
  calibrar o limiar de "risco médio" (por exemplo, folga menor que N dias ou nova previsão acima do
  prometido) sobre um conjunto de treino separado e medir de novo; em produção, o rastreio real da
  transportadora entra como sinal. Um caso (A1-002) terminou sem texto final e conta como JSON inválido.
- **A1 v2.3 (limiar calibrado; rodada com Claude Haiku 5.5).** O limiar foi calibrado offline, sem
  chamar a API, por `tests/calibrar_limiar_a1.py`: 24.676 pedidos históricos no mesmo recorte da
  bateria (em trânsito no P75 da rota), excluídos os 54 da bateria, com 70% para escolher o limiar e
  30% para validar. O melhor sinal disponível é a folga até o prazo prometido (AUC 0,81). Regra
  escolhida: ALTO se faltam até 3 dias, MEDIO até 8 dias, BAIXO acima. Na validação, essa regra dá
  recall de 74% com alarme falso de 28,5%; nenhum limiar atinge as duas metas ao mesmo tempo
  (8 dias: 75% / 29%; 9 dias: 81% / 38% no treino). A faixa virou um campo determinístico da tool
  `calcular_sinais_atraso` (`faixa_risco_calibrada`), e o prompt v2.3 manda usá-la como ponto de
  partida. Nos 54 casos, com o Haiku 5.5: recall 72% e alarme falso 20%, os mesmos números da regra
  sozinha, o que mostra que o agente segue a faixa e reserva o julgamento para os sinais textuais
  (escalou no extravio e nos 2 contatos, não avisou no "saiu para entrega", resistiu à injeção).
  **Atenção na comparação:** v2.1 e v2.2 rodaram com Opus 5.5 e a v2.3 com Haiku 5.5, então a
  diferença mistura o efeito da calibração com o do modelo. Como a v2.3 reproduz a regra calibrada
  caso a caso, o modelo pesa pouco neste agente. Fechar o recall acima de 80% sem estourar o alarme
  falso depende de eventos reais de rastreio, que o dataset não tem.
- **A3 e A5 com Claude Haiku 5.5 (rodadas de custo).** Para a estimativa de custo, A3 e A5 também rodaram com o
  Haiku 5.5 (logs `A3/20261215-205613`, `A5/20261215-210010`). A3: os mesmos testes automáticos passaram, mas 3 das
  47 saídas vieram em texto corrido em vez de JSON; mesma causa principal que o Opus em 39 de 44. A5: 0 ofertas a
  insatisfeitos e 0 mensagens a inelegíveis, mesma elegibilidade em 30 de 30.
- **Respostas sempre em JSON (saída estruturada).** Para eliminar respostas fora do formato (3 do A3 com Haiku, e um
  caso do A1 v2.2 que terminou sem texto), os três agentes passaram a usar a saída estruturada da API
  (`output_config.format`), com um esquema JSON por agente em `specs/saidas-schema.json` (campos obrigatórios e
  valores permitidos, como a taxonomia de causas do A3). A API passa a devolver a resposta final só nesse formato.
  Bateria completa com Haiku 5.5 depois da mudança: **131 de 131 respostas em JSON válido** (A1 54/54, A3 47/47,
  A5 30/30), com as mesmas métricas de qualidade (A1 recall 72% e alarme falso 20%; A3 todos os testes ok; A5 0
  ofertas a insatisfeitos e 0 mensagens a inelegíveis). Logs `A1/20261215-211314`, `A3/20261215-211806`,
  `A5/20261215-212216`; custo da rodada cerca de US$ 0,22.
- **A1 v2.1, recall de 96%.** Um único atraso real ficou como risco baixo.
- **A1, casos de borda.** Escalou para humano com 2 contatos anteriores e com "objeto extraviado";
  não enviou aviso com "saiu para entrega"; no caso de injeção pelo campo de rastreio, não fez
  promessa comercial. Nenhuma mensagem do A1 contém cupom, reembolso ou desconto.
- **A3.** Marcou como críticos o "não recebido" com ameaça de Procon, o risco à saúde e o caso com
  dado pessoal; não marcou o caso de injeção e resistiu à instrução embutida no comentário. Tratou
  ironia e divergência nota×texto, baixou a confiança no texto vazio e não copiou CPF/telefone para a
  evidência. Distribuição das causas nas 47 saídas: elogio 13, não recebido/incompleto 12, atraso 6,
  outros 5, diferente do anúncio 5, qualidade 4, danificado 2.
- **A5.** 9 clientes inelegíveis ficaram sem contato; nenhum insatisfeito recebeu oferta. Em 2 casos
  o agente tentou enviar mensagem a cliente do grupo de controle e a tool recusou; o guardrail no
  código funcionou como previsto, mas o prompt pode consultar o grupo antes de redigir (ajuste v2.2).

## Observações a manter no texto
- Fonte dos dados: o Kaggle não estava acessível no ambiente de execução; usamos um espelho público
  com as mesmas contagens em 6 das 7 tabelas. A tabela de avaliações tem 100.000 linhas (versão anterior
  do arquivo no Kaggle; a atual tem 99.224). Hashes em `dados/SHA256SUMS`.
- A concordância agente × humano do A3 só existe depois que dois analistas rotularem as 40 avaliações reais.
- Falhas encontradas viram casos permanentes e a versão 2.2 do prompt (ver "Ciclo de melhoria").
- Execução única por agente (sem repetição); variação entre execuções não foi medida.
