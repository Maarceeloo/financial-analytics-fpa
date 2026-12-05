# VitaAlimentos | Financial Analytics & FP&A

[English](README_EN.md) · [Guia de execução](GUIA_RAPIDO.md) · [Validação](docs/validacao_consolidada.json)

Estudo de caso de uma indústria fictícia de alimentos, integrando finanças, controladoria e análise de dados. O objetivo é diagnosticar desvios, avaliar rentabilidade e liquidez e apoiar decisões gerenciais.

## Demonstra??o em v?deo

[![Assistir ? demonstra??o](images/01_menu_principal.png)](docs/VitaAlimentos_Demonstracao.mp4)

[? Assistir ao v?deo demonstrativo (59 segundos)](docs/VitaAlimentos_Demonstracao.mp4)

## Resultados — janeiro a agosto de 2026

| Indicador | Realizado | Orçado |
|---|---:|---:|
| Receita líquida | R$ 7.709.026 | R$ 7.404.606 |
| EBITDA | R$ 1.257.654 | R$ 1.417.590 |
| Margem EBITDA | 16,31% | 19,14% |
| Lucro líquido | R$ 628.506 | R$ 762.986 |

Receita +4,11%, EBITDA −11,28%, margem −2,83 p.p. O CPV excede o orçamento em R$ 402.238. O PVM explica matematicamente o desvio de receita de R$ 304.420, predominantemente por volume. O caixa modelado fecha agosto em R$ 1.344.137,16.

## Dashboard Power BI

Sete páginas: Menu Principal, Visão Executiva, Análise de DRE, Análise de Desempenho (PVM), Fluxo de Caixa, Forecast e Projeções, Recomendações Estratégicas. Cenários conservador, base e otimista; simulações de redução de CPV e recuperação de recebíveis. [Baixar o Power BI interativo (.pbix)](powerbi/VitaAlimentos_Financial_Analytics.pbix). Abra no Power BI Desktop; para explorar os dados importados, não é necessário atualizar a conexão. Para atualizar, configure seu próprio SQL Server e banco `Portfolio_FPA`.

## Arquitetura

Excel/CSV → Python (geração, transformação e validação) → SQL Server (carga e consultas) → Power BI (DAX e visualização).

- `data/raw`: fontes e transações sintéticas; histórico anual 2023–2025 e orçamento 2026, realizado jan–ago.
- `data/premissas`: movimentos de caixa e projeções de caixa versionados.
- `data/derived`: PVM, aging, caixa e forecast set–dez.
- `python`: geração, consolidação, validação e carga transacional.
- `sql`: estrutura, consultas e verificações.
- `excel`: bases de referência e consolidado atualizado.
- `docs`: evidências e metodologia.

## Metodologia e limites

PVM sequencial volume → mix → preço líquido, incluindo deduções no preço. Forecast DRE: orçamento × índice realizado/orçado jan–ago (limitado a 80–120%); fatores 95%, 100%, 105% para receita bruta, deduções e CPV. Caixa inicial fictício de R$ 1,2 milhão. Projeções de caixa preservadas como premissas, não recalculadas a partir de uma fórmula integral indisponível. Caixa dezembro: R$ 2,536 mi / 2,590 mi / 2,645 mi. Recuperação de recebíveis afeta caixa, não EBITDA; redução de CPV simula efeito sobre o período realizado, mantidas demais variáveis.

Todos os dados são simulados. Não há conciliação bancária real nem inferência causal a partir de preços/volumes sintéticos. O aging cobre os títulos da base, não todo o passivo. Não há modelo completo de estoques, dívida ou balanço patrimonial. O histórico está disponível na base, não necessariamente nas páginas do PBIX.

## Reprodução

Siga o [guia](GUIA_RAPIDO.md). Validação Python local e na revisão do pacote: 70 testes aprovados, zero falhas. O dry-run reconheceu 16 tabelas, sem conexão ao banco. No SQL Server existente, as 16 tabelas e os principais totais de DRE, PVM e caixa foram conferidos e coincidiram. A carga em banco vazio e a atualização bem-sucedida do PBIX ainda não foram confirmadas de forma independente. O arquivo original de Excel é referência histórica, não uma planilha recalculada integralmente. O staging com erros intencionais não deve ser carregado como faturamento oficial.

## Responsabilidade das ferramentas

- **Python:** geração de transações sintéticas, consolidação, PVM, aging, forecast da DRE e validação automatizada. Projeções de caixa são premissas versionadas.
- **SQL Server:** 16 tabelas, regras de integridade, consultas analíticas e verificações de conciliação.
- **Power BI / DAX:** indicadores, cenários interativos e simulações de sensibilidade.
- **Excel:** bases de referência e consolidação.

## Diagnóstico e recomendações estratégicas

Vender mais nem sempre significa ganhar mais. O crescimento da receita foi puxado por volume, com efeito preço praticamente nulo. Bebida Vegetal apresenta a menor margem EBITDA entre as três linhas. Em agosto, os recebíveis vencidos somam cerca de R$ 1,34 milhão; também há fornecedores vencidos. No cenário base, o déficit projetado de EBITDA anual é de aproximadamente R$ 244 mil frente ao orçamento.

| Área | Ação recomendada |
|---|---|
| Compras e Produção | Revisar insumos, perdas e eficiência produtiva |
| Comercial e Controladoria | Revisar preço e rentabilidade da Bebida Vegetal |
| Financeiro | Intensificar cobrança e revisar política de crédito |
| Tesouraria | Conciliar e renegociar títulos de fornecedores |
| FP&A e Diretoria | Elaborar plano de recuperação do EBITDA |

## Simulações de impacto financeiro

| Cenário hipotético | Impacto potencial |
|---|---|
| Redução de 3% do CPV realizado (jan–ago) | Economia de R$ 146,86 mil; margem EBITDA de 16,31% para 18,22% |
| Recuperação de 20% dos recebíveis vencidos em agosto | Entrada de R$ 267,48 mil; caixa de R$ 1,34 mi para R$ 1,61 mi |

Simulações independentes, mantendo as demais variáveis constantes. Não representam ganhos realizados nem previsão garantida; a recuperação de recebíveis não aumenta o EBITDA.

## Galeria do dashboard

### Menu Principal

![Menu Principal](images/01_menu_principal.png)

### Visão Executiva

![Visão Executiva](images/02_visao_executiva.png)

### Análise de DRE

![Análise de DRE](images/03_analise_dre.png)

### Análise de Desempenho (PVM)

![Análise de Desempenho (PVM)](images/04_analise_desempenho.png)

### Fluxo de Caixa e Capital de Giro

![Fluxo de Caixa e Capital de Giro](images/05_fluxo_caixa.png)

### Forecast e Projeções

![Forecast e Projeções](images/06_forecast_projecoes.png)

### Recomendações Estratégicas

![Recomendações Estratégicas](images/07_recomendacoes_estrategicas.png)

