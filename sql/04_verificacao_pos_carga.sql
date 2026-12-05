USE Portfolio_FPA;
GO
SELECT 'Produtos' AS tabela,COUNT(*) AS linhas FROM dbo.Produtos
UNION ALL SELECT 'DRE_Referencia_2026',COUNT(*) FROM dbo.DRE_Referencia_2026
UNION ALL SELECT 'Faturas',COUNT(*) FROM dbo.Faturas
UNION ALL SELECT 'TitulosReceber',COUNT(*) FROM dbo.TitulosReceber
UNION ALL SELECT 'Recebimentos',COUNT(*) FROM dbo.Recebimentos
UNION ALL SELECT 'Custos',COUNT(*) FROM dbo.Custos
UNION ALL SELECT 'Despesas',COUNT(*) FROM dbo.Despesas
UNION ALL SELECT 'TitulosPagar',COUNT(*) FROM dbo.TitulosPagar
UNION ALL SELECT 'Pagamentos',COUNT(*) FROM dbo.Pagamentos
UNION ALL SELECT 'PVM_Receita_Liquida',COUNT(*) FROM dbo.PVM_Receita_Liquida
UNION ALL SELECT 'Aging_Titulos',COUNT(*) FROM dbo.Aging_Titulos
UNION ALL SELECT 'Movimentos_Caixa_Modelados',COUNT(*) FROM dbo.Movimentos_Caixa_Modelados
UNION ALL SELECT 'Fluxo_Caixa_Modelado',COUNT(*) FROM dbo.Fluxo_Caixa_Modelado
UNION ALL SELECT 'Forecast_Contas',COUNT(*) FROM dbo.Forecast_Contas
UNION ALL SELECT 'Forecast_DRE',COUNT(*) FROM dbo.Forecast_DRE
UNION ALL SELECT 'Forecast_Caixa',COUNT(*) FROM dbo.Forecast_Caixa;
GO
SELECT tipo, SUM(receita_liquida) AS receita_liquida, SUM(cpv) AS cpv, SUM(despesas_operacionais) AS despesas, SUM(ebitda) AS ebitda
FROM dbo.DRE_Referencia_2026 WHERE mes<=8 GROUP BY tipo;
GO
SELECT SUM(desvio_total-(efeito_volume+efeito_mix+efeito_preco_liquido)) AS erro_pvm FROM dbo.PVM_Receita_Liquida;
SELECT SUM(saldo_final-(saldo_inicial+entradas-saidas)) AS erro_caixa FROM dbo.Fluxo_Caixa_Modelado;
SELECT SUM(valor_original-liquidado_ate_corte-saldo_aberto) AS erro_aging FROM dbo.Aging_Titulos;
GO

SELECT cenario,mes,saldo_final FROM dbo.Forecast_Caixa ORDER BY cenario,mes;
