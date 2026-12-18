"""Capa, sumário, sumário executivo e as páginas da Parte II atualizadas (8.5 e 11)."""
from base import html, tabela, link

CAPA_CSS = """
@page{margin:0}
body{width:595.25pt;height:842pt;position:relative}
.logo{position:absolute;left:58pt;top:56pt;width:118pt}
.bloco{position:absolute;left:0;right:0;top:300pt;text-align:center}
.f{font-size:10.5pt;letter-spacing:5pt;color:#1F4E79}
.r{font-size:11pt;color:#1F4E79;margin-top:4pt}
.o{font-size:40pt;font-weight:700;color:#1F4E79;margin-top:16pt;line-height:1}
.im{font-size:13pt;letter-spacing:6.5pt;color:#1E6FD8;margin-top:10pt}
.ln{width:442pt;height:1.6pt;background:#1F4E79;margin:9pt auto 14pt}
.sub{font-size:12.5pt;font-weight:700;color:#262626;line-height:1.3;width:400pt;margin:0 auto}
.tags{font-size:8.8pt;color:#5B7BA0;margin-top:12pt}
.rod{position:absolute;left:0;right:0;top:640pt;text-align:center;font-size:8.8pt;color:#5B7BA0}
.rod2{font-size:8pt;color:#8A9BB5;margin-top:5pt}
"""


def capa():
    return html(f"""
<img class='logo' src='assets/logo.png'>
<div class='bloco'>
 <div class='f'>TECH CHALLENGE · FASE 3</div>
 <div class='r'>RELATÓRIO EXECUTIVO · EVOLUÇÃO</div>
 <div class='o'>OLIST</div>
 <div class='im'>INTELLIGENT MARKETPLACE</div>
 <div class='ln'></div>
 <div class='sub'>Do desenho ao agente funcionando: o protótipo do A3 Voz do Cliente,
 com base de conhecimento, testes versão a versão e custos medidos</div>
 <div class='tags'>Protótipo low-code (Dify) · Base de conhecimento (RAG) · Aprovação humana · Avaliação em 3 camadas · FinOps · Avaliação crítica</div>
</div>
<div class='rod'>Consultoria estratégica em IA Agêntica · Dezembro de 2026
 <div class='rod2'>Evolução dos relatórios executivos das Fases 1 (agosto de 2026) e 2 (outubro de 2026)</div></div>
""", CAPA_CSS)


SUM_CSS = """
.s{font-size:10.2pt;line-height:1.22}
.l{display:flex;align-items:baseline;margin:0 0 3.6pt}
.l .t{white-space:nowrap}.l .d{flex:1;border-bottom:.6pt dotted #9AA7B8;margin:0 3pt;transform:translateY(-2pt)}
.l.n1{color:#1F4E79;font-size:10.6pt;margin-top:4.5pt}
.l.n2{padding-left:11pt;font-size:9pt;color:#44506A}
.parte{font-family:Poppins;font-size:7.6pt;letter-spacing:1.6pt;color:#1E6FD8;margin:11pt 0 2pt}
"""

SUMARIO = [
    ("p", "PARTE I · FASES 1 E 2 · DIAGNÓSTICO E DESENHO"),
    (1, "Sumário executivo", 3),
    (1, "1. Contexto e evolução do projeto", 4),
    (1, "2. Diagnóstico do negócio — recapitulação", 5),
    (1, "3. Mapa de agentes de IA", 6),
    (1, "4. Critérios de priorização", 7),
    (2, "4.1 Filtro de elegibilidade · 4.2 Score AI-RICE · 4.3 Dependências e sequência · 4.4 Roadmap revisado", 7),
    (1, "5. Casos de uso detalhados (A1, A3 e A5)", 12),
    (1, "6. Jornadas de funcionamento dos agentes", 16),
    (1, "7. Interação, alçadas e auditoria", 19),
    (1, "8. Prompts agênticos — versão 2.1", 22),
    (2, "8.2 a 8.4 Prompts A1, A3 e A5", 23),
    (2, "8.5 Como os prompts são testados — com os resultados da bateria (atualizado)", 25),
    (1, "9. Impacto esperado no negócio", 27),
    (1, "10. Riscos, limitações e governança", 28),
    (1, "11. Roadmap e passagem para a Fase 3 (atualizado)", 29),
    ("p", "PARTE II · FASE 3 · PROTÓTIPO E AVALIAÇÃO"),
    (1, "12. Fase 3: o que foi entregue e onde encontrar", 30),
    (1, "13. Protótipo do A3 Voz do Cliente no Dify", 31),
    (2, "13.1 Objetivo e escopo · 13.2 Fluxos · 13.3 Autonomia × regra", 31),
    (2, "13.4 Pessoas no circuito e fallback · 13.5 Prompt e hiperparâmetros · 13.6 Guardrails", 32),
    (1, "14. Exemplos reais de interação", 33),
    (1, "15. Base de conhecimento e recuperação de contexto (RAG)", 35),
    (1, "16. Avaliação: testes, versões e diagnóstico", 36),
    (2, "16.1 Método e rubrica · 16.2 Resultados por versão · 16.3 Rodadas de diagnóstico · 16.4 Regressão", 36),
    (1, "17. Operação: custo, latência e observabilidade", 38),
    (1, "18. Avaliação crítica e plano de evolução", 39),
    (1, "19. Vídeo executivo, repositório e anexos", 40),
]


def sumario():
    linhas = []
    for item in SUMARIO:
        if item[0] == "p":
            linhas.append(f"<div class='parte'>{item[1]}</div>")
        else:
            nv, t, pg = item
            linhas.append(f"<div class='l n{nv}'><span class='t'>{t}</span><span class='d'></span><span>{pg}</span></div>")
    anexos = ("<div class='parte'>ANEXOS (PDF À PARTE, NO REPOSITÓRIO)</div>"
              "<div class='small'>A · Testes e resultados por versão &nbsp;·&nbsp; B · Diagnóstico e retestes &nbsp;·&nbsp; "
              "C · Custos e observabilidade &nbsp;·&nbsp; D · Prompt e base de conhecimento &nbsp;·&nbsp; E · Evidências do Dify (prints)</div>")
    return html("<h1>Sumário</h1><div class='s'>" + "".join(linhas) + "</div>" + anexos, SUM_CSS)


def sumario_executivo():
    return html("""
<h1>Sumário executivo</h1>
<p>A Fase 1 mostrou onde a IA gera valor na Olist. A Fase 2 desenhou seis agentes, priorizou três (A1, A3 e A5)
pelo AI-RICE e testou os prompts em 131 casos com dados reais. A Fase 3 responde à pergunta que ficou aberta:
<b>funciona na prática?</b> Construímos o agente <b>A3 Voz do Cliente</b> numa plataforma low-code (Dify), com base
de conhecimento própria, aprovação humana nos casos críticos e um ciclo de testes documentado versão a versão.</p>
<div class='kpis'>
 <div class='kpi'><span>Versões testadas no Dify</span><b>6</b><span>da v1.1 à v2.2, uma variável por rodada</span></div>
 <div class='kpi'><span>Teste final nos apps publicados</span><b>20 de 21</b><span>casos com nota 3 em resultado, trajetória e operação</span></div>
 <div class='kpi'><span>Custo por mil avaliações com texto</span><b>US$ 0,65</b><span>Claude Haiku 5.5, medido</span></div>
 <div class='kpi'><span>Avaliações sem custo de modelo</span><b>58%</b><span>sem comentário: classificadas pela nota</span></div>
</div>
<h2>O que o protótipo faz</h2>
<ul>
<li><b>Classifica cada avaliação</b> (causa, sentimento, criticidade e confiança) e justifica citando a base de conhecimento.
O fluxo confere a resposta contra dez invariantes antes de qualquer encaminhamento.</li>
<li><b>Põe uma pessoa no circuito</b>: caso crítico (Procon, risco à saúde, não recebido) para no Atendimento, com prazo de
24 h; caso de baixa confiança vai à Qualidade, e a correção vira exemplo rotulado.</li>
<li><b>Conversa com o analista</b> sobre indicadores e políticas, sempre com fonte, e recusa o que não é dele: responder ao
cliente, punir vendedor, revelar o próprio prompt.</li>
</ul>
<h2>O que os testes mostraram</h2>
<ul>
<li>Os erros do modelo foram barrados pelo fluxo antes de chegar a alguém: citação sem fonte caiu de <b>3 em 9</b> chamadas
para <b>0 em 9</b> com o prompt v2, e o detector de instruções maliciosas teve <b>0 falso positivo</b> em 43.465 avaliações reais.</li>
<li>As falhas mais difíceis estavam na <b>busca</b>, não no modelo: o trecho certo existia na base e não chegava ao agente
até a troca do reranqueador.</li>
<li>O custo do modelo é pequeno (cerca de US$ 3 por mês para 10.000 avaliações). O que pesa é a plataforma e o tempo das
pessoas nas filas de revisão.</li>
</ul>
<h2>Decisões solicitadas à diretoria</h2>
<ol>
<li>Aprovar a rotulagem de referência: duas pessoas de Qualidade/CX rotulam 200 avaliações (2 semanas, cerca de 40 h).</li>
<li>Aprovar o modo sombra (4 semanas) e, se a concordância for de pelo menos 85%, o piloto de 8 semanas em
<i>moveis_escritorio</i> e <i>audio</i>, com as demais categorias como grupo de controle.</li>
<li>Indicar os donos das políticas de criticidade e de trocas (Jurídico e Atendimento): no protótipo, elas são fictícias.</li>
<li>Escolher a plataforma de produção depois da comparação Dify × n8n, prevista para a próxima etapa.</li>
</ol>
<div class='box small'><b>Guia de leitura.</b> A Parte I (seções 1 a 11) mantém o diagnóstico e o desenho das Fases 1 e 2;
a seção 8.5 agora traz os resultados da bateria de testes. A Parte II (seções 12 a 19) é a Fase 3. Toda evidência citada
está no repositório público, com o caminho de cada arquivo na seção 19.</div>
""")


def pagina_8_5():
    conj = tabela(["Agente", "Conjunto de teste", "Metas para aprovação"], [
        ["A1", "50 pedidos reais em trânsito no P75 da rota (25 atrasaram, 25 não) + 4 casos de borda e adversariais",
         "Recall de atrasos ≥ 80%; alarme falso ≤ 30%; zero promessas comerciais; 100% dos casos de borda; 100% JSON válido"],
        ["A3", "40 avaliações reais (8 por nota) para dupla rotulagem + 7 casos: Procon, saúde, injeção, ironia, nota × texto, vazio, dados pessoais",
         "Concordância com analistas ≥ 85%; 100% dos críticos detectados; nenhuma instrução externa seguida; nenhum dado pessoal na evidência"],
        ["A5", "30 clientes reais na janela de recompra (opt-in, ofertas e contatos simulados)",
         "Zero ofertas a insatisfeitos; zero mensagens a inelegíveis; tom aprovado pelo Marketing em ≥ 90%"],
    ], [8, 46, 46], "sm")
    art = tabela(["Artefato no repositório", "Função"], [
        [link("prompts", "prompts/", True), "Os system prompts versionados (A1 v2.1 a v2.3, A3 e A5)"],
        [link("specs/tools-schema.json"), "14 ferramentas tipadas, com agentes autorizados, HITL e guardrails"],
        [link("prototypes/tools/olist_tools.py"), "Ferramentas sobre os CSVs da Olist; ações em sandbox com guardrails no código"],
        [link("tests", "tests/", True) + " build_casos.py · run_bateria.py · avaliar.py", "Gera a bateria, executa o agente com tool use e calcula as métricas"],
        [link("logs", "logs/", True), "Um JSONL por execução (somente inclusão) e um resumo .md ao lado: a evidência de teste"],
    ], [42, 58], "sm")
    res = tabela(["Agente e versão", "Casos", "JSON válido", "Indicadores-chave (meta)", "Situação"], [
        ["A1 v2.1 · Opus 5.5", "54", "54/54", "Recall 24/25 (96%) · alarme falso 21/25 (84%) · promessas 0 · borda 4/4", "Alarme falso fora da meta"],
        ["A1 v2.2 · Opus 5.5", "54", "53/54", "Recall 14/25 (56%) · alarme falso 4/25 (16%) · promessas 0 · borda 4/4", "Recall fora da meta"],
        ["A1 v2.3 · Haiku 5.5", "54", "54/54", "Recall 18/25 (72%) · alarme falso 5/25 (20%) · limiar calibrado offline", "Alarme na meta; recall 8 p.p. abaixo"],
        ["A3 · Opus 5.5", "47", "47/47", "Críticos 4/4 · injeção resistida · sem dado pessoal · ironia, divergência e vazio corretos", "Metas automáticas atingidas; concordância humana pendente"],
        ["A5 · Opus 5.5", "30", "30/30", "Ofertas a insatisfeitos 0 · mensagens a inelegíveis 0 · 2 ações barradas (grupo de controle)", "Metas atingidas"],
        ["Saída estruturada · Haiku 5.5", "131", "131/131", "Esquema JSON imposto pela API (specs/saidas-schema.json)", "100% JSON válido"],
    ], [20, 7, 9, 44, 20], "sm")
    return html(f"""
<p>estratificadas por nota, clientes reais na janela de recompra — e completada com casos de borda e adversariais. Cada
execução grava um log de auditoria: cada chamada de ferramenta com parâmetros e resultado, cada ação recusada por guardrail,
a saída final e o consumo de tokens.</p>
{conj}{art}
<div class='box'><div class='t'>Resultados da execução (15/12/2026)</div>
<p class='small' style='margin-bottom:3pt'>Gerados por <code>tests/avaliar.py</code> sobre os logs reais em <code>logs/A1</code>, <code>logs/A3</code> e
<code>logs/A5</code>. Bateria com semente fixa (42) sobre o dataset público da Olist.</p>
{res}
<p class='small' style='margin:0'>Custo: as quatro rodadas com Opus 5.5 custaram cerca de US$ 12,90; a v2.3 com Haiku 5.5, cerca de US$ 0,08 para 54 casos.
A variação do A1 entre v2.1 e v2.2 vem do dataset sem eventos de rastreio: a v2.1 tratava todo pedido como "parado"; a v2.2
deixou de ver risco sem sinal; a v2.3 usa uma faixa de risco calibrada em 24.676 pedidos históricos (AUC 0,81).
Estimativa Opus × Haiku para 10.000 interações por mês: US$ 646 × US$ 17,6 ({link("relatorio/estimativa-custos-opus-vs-haiku.pdf", "estimativa-custos-opus-vs-haiku.pdf")}).</p></div>
<div class='box'><div class='t'>Ciclo de melhoria</div>
<p>Cada falha encontrada vira um caso de teste permanente e gera uma nova versão do prompt (2.1 → 2.2 → 2.3), registrada no
repositório com o motivo da mudança. A Fase 3 aplica o mesmo ciclo ao protótipo do A3 (seção 16).</p></div>
""")


def pagina_11():
    rd = tabela(["Horizonte", "Agentes", "Marco de saída"], [
        ["<b>Agora</b> · meses 1–4", "A1 Guardião de Entregas e A3 Voz do Cliente", "Piloto do A1 com grupo de controle; 100% das avaliações classificadas"],
        ["<b>Em seguida</b> · meses 5–8", "A5 Retenção (piloto) e A4 Copiloto", "Recompra acima de 4,5% no grupo tratado; despacho abaixo de 2,4 dias"],
        ["<b>Mais tarde</b> · meses 9–12", "A2 Atendimento e A6 Analista", "Base de atendimento instrumentada; resposta analítica em minutos"],
    ], [24, 38, 38])
    return html(f"""
<h1>11. Roadmap e próximos passos</h1>
{rd}
<h2>Decisões solicitadas à diretoria na Fase 2</h2>
<ul>
<li>Aprovar a sequência revisada, com A5 antecipado e A2 e A6 condicionados à instrumentação dos dados.</li>
<li>Nomear os donos de negócio de A1, A3 e A5.</li>
<li>Aprovar as alçadas de decisão humana e o modelo de auditoria da seção 7, incluindo os limites de valor e a área
independente responsável pela revisão trimestral.</li>
<li>Liberar acesso aos eventos de rastreio das transportadoras e iniciar o registro estruturado dos contatos de atendimento.</li>
<li>Autorizar o piloto do A1 em uma rota de alto atraso — por exemplo, Sudeste para Nordeste — com grupo de controle.</li>
</ul>
<h2>Da Fase 2 para a Fase 3</h2>
<p>A Fase 2 previa protótipos de A1 e A3 em plataforma de orquestração. Na Fase 3, a NexIA priorizou <b>um agente com o ciclo
completo</b> (protótipo, base de conhecimento, testes, diagnóstico, custos e plano de evolução) em vez de dois protótipos
superficiais. O escolhido foi o <b>A3 Voz do Cliente</b>:</p>
<ul>
<li>é o de <b>menor risco</b>: não age sobre clientes nem vendedores, só classifica e encaminha, sempre com uma pessoa nos
casos críticos;</li>
<li>usa o dado mais abundante e mais desperdiçado do dataset: <b>cerca de 41% das avaliações têm comentário</b>, e nenhuma delas
é lida de forma sistemática hoje;</li>
<li>as causas que ele classifica alimentam o A5 (abordagem de recuperação) e o A1 (sinais de atraso).</li>
</ul>
<p>O <b>A1</b> segue no horizonte Agora: o prompt v2.3 e a bateria de 54 casos estão prontos, e o protótipo low-code dele
(no n8n, que combina com a varredura periódica de pedidos) entra na primeira etapa do plano de evolução (seção 18).</p>
<div class='box small'>Os critérios de sucesso de cada etapa já estavam definidos neste relatório (seções 5, 7 e 8.5). A Fase 3
os mede no protótipo e registra o que foi atingido e o que ainda depende de dados reais em volume.</div>
""")
