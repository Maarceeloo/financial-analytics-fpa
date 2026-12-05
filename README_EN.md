# VitaAlimentos | Financial Analytics & FP&A

[Português](README.md) · [Setup guide (PT)](GUIA_RAPIDO.md)

A synthetic food manufacturing case study combining financial planning, controlling, accounting and data analytics to diagnose budget variances and support management decisions.

## Video demonstration

[![Watch the demonstration](images/01_menu_principal.png)](docs/VitaAlimentos_Demonstracao.mp4)

[? Watch the dashboard demonstration (59 seconds, Portuguese captions)](docs/VitaAlimentos_Demonstracao.mp4)

## Key findings (Jan–Aug 2026)

| Metric | Actual | Budget |
|---|---:|---:|
| Net revenue | BRL 7,709,026 | BRL 7,404,606 |
| EBITDA | BRL 1,257,654 | BRL 1,417,590 |
| EBITDA margin | 16.31% | 19.14% |
| Net income | BRL 628,506 | BRL 762,986 |

Revenue exceeded budget by 4.11%, while EBITDA fell short by 11.28%. COGS exceeded budget by BRL 402,238. The net revenue variance of BRL 304,420 is reconciled through a price-volume-mix bridge. Modeled August closing cash is BRL 1,344,137.16.

## Deliverables

Seven Power BI pages: navigation menu, executive overview, management P&L, performance/PVM, cash flow and working capital, forecast, and strategic recommendations. Interactive scenarios and sensitivity analysis for COGS reduction and overdue receivables recovery.

[Download the interactive Power BI report (.pbix)](powerbi/VitaAlimentos_Financial_Analytics.pbix). Open in Power BI Desktop; imported data can be explored without refreshing the connection. To refresh, configure your own SQL Server and `Portfolio_FPA` database.

**Stack:** Excel/CSV → Python → SQL Server → Power BI/DAX.

The repository includes raw synthetic data, versioned cash assumptions, derived datasets, Python validation and transactional loading scripts, SQL schema and analytical queries, Excel workbooks and the original Power BI report.

## Methodology

Annual historical data for 2023–2025; monthly budget for 2026 and actuals through August. Sequential volume–mix–net price decomposition, with deductions included in net price. September–December P&L forecast uses budget adjusted by the Jan–Aug actual-to-budget ratio capped at 80–120%; revenue, deductions and COGS use scenario factors of 95%, 100% and 105%. Cash starts at a fictional BRL 1.2 million. December modeled cash is BRL 2.536m, 2.590m and 2.645m across the three scenarios. Cash projections are versioned assumptions, not a fully regenerated cash forecast. Receivables recovery affects cash rather than EBITDA; COGS sensitivity holds other variables constant.

## Reproduction and limitations

Run `python python/consolidar_e_validar.py`, then `python python/carregar_sqlserver.py --dry-run`. For SQL Server setup, execute scripts 01 and 03 in a test database and load using the Python loader with the appropriate server and authentication settings. Run script 04 and refresh the PBIX locally. See the Portuguese setup guide for details.

All figures are fictional. Synthetic price and volume data do not establish real-world causality. Cash is not bank-reconciled; the model does not include a full balance sheet, inventory or debt schedule. Historical data is available in the source files. Python validation passed locally and in the package review (70 checks, zero failures). The loader dry-run recognized 16 tables without connecting to SQL Server. The existing local SQL Server database was checked: all 16 tables and key P&L, PVM and cash forecast totals matched. A fresh database load and a successful Power BI refresh have not been independently confirmed. Original Excel formulas were not independently recalculated.

## Technology responsibilities

- **Python:** synthetic transaction generation, consolidation, PVM, aging, P&L forecasting and automated validation. Cash projections are versioned inputs.
- **SQL Server:** 16 tables, integrity rules, analytical queries and reconciliation checks.
- **Power BI / DAX:** KPIs, interactive scenarios and sensitivity analysis.
- **Excel:** reference and consolidated workbooks.

## Financial diagnosis and strategic recommendations

Higher sales do not necessarily mean higher profits. Revenue growth was volume-driven, with a negligible net price effect. Plant-based beverages have the lowest EBITDA margin among the three product lines. August overdue receivables amount to approximately BRL 1.34m, and supplier payments are also overdue. The base scenario projects an annual EBITDA shortfall of approximately BRL 244k against budget.

| Responsible area | Recommended action |
|---|---|
| Procurement and Production | Review inputs, waste and production efficiency |
| Sales and Controlling | Review plant-based beverage pricing and profitability |
| Finance | Strengthen collections and review credit policy |
| Treasury | Reconcile and renegotiate supplier balances |
| FP&A and Executive Management | Develop an EBITDA recovery plan |

## Financial sensitivity analysis

| Hypothetical scenario | Potential impact |
|---|---|
| 3% reduction in actual Jan–Aug COGS | BRL 146.86k savings; EBITDA margin rises from 16.31% to 18.22% |
| Recovery of 20% of August overdue receivables | BRL 267.48k cash inflow; cash rises from BRL 1.34m to 1.61m |

Independent simulations holding other variables constant. These are not realized gains or guaranteed forecasts; receivables recovery does not increase EBITDA.

## Dashboard gallery

### Navigation menu

![Navigation menu](images/01_menu_principal.png)

### Executive overview

![Executive overview](images/02_visao_executiva.png)

### Management P&L

![Management P&L](images/03_analise_dre.png)

### Performance (PVM)

![Performance (PVM)](images/04_analise_desempenho.png)

### Cash flow and working capital

![Cash flow and working capital](images/05_fluxo_caixa.png)

### Forecast and scenarios

![Forecast and scenarios](images/06_forecast_projecoes.png)

### Strategic recommendations

![Strategic recommendations](images/07_recomendacoes_estrategicas.png)

