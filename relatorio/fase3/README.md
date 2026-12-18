# Relatório executivo · Fase 3

| Arquivo | Conteúdo |
|---|---|
| `Relatorio_Executivo_Olist_Fase3.pdf` | Relatório completo (40 páginas): Fases 1 e 2 (seções 1 a 11, com 8.5 e 11 atualizadas) e Fase 3 (seções 12 a 19) |
| `anexos/Anexo_A_Testes_e_resultados_por_versao.pdf` | Rubrica e as 59 linhas do plano de testes (`docs/fase3/04_plano_testes_e_baseline.csv`) |
| `anexos/Anexo_B_Diagnostico_e_retestes.pdf` | `docs/fase3/05_diagnostico_e_retestes.md` |
| `anexos/Anexo_C_Custos_e_observabilidade.pdf` | `docs/fase3/06_finops_e_observabilidade.md` |
| `anexos/Anexo_D_Prompt_e_base_de_conhecimento.pdf` | Prompt v2 do A3 e a base K3, K5 e K6 usada no Dify |
| `anexos/Anexo_E_Evidencias_Dify.pdf` | Prints das execuções no Dify (`docs/fase3/evidencias/`) |
| `NexIA_Olist_Fase3_video.pptx` · `gerar_ppt_video.js` | Apresentação de apoio ao vídeo (narração nas notas) e seu gerador |
| `fonte/` | Geradores: `gerar_relatorio_fase3.py` (parte do PDF da Fase 2 v2.1 e renderiza as páginas novas em HTML com o Chromium) e `gerar_anexos_fase3.py` |

Para regenerar: `python relatorio/fase3/fonte/gerar_relatorio_fase3.py` e `python relatorio/fase3/fonte/gerar_anexos_fase3.py`
(requer Node com Playwright, `pypdf`, `reportlab`, `markdown` e a fonte Carlito).
O link do vídeo da Fase 3 fica em `VIDEO_F3`, no início de `fonte/paginas_fase3.py`.
