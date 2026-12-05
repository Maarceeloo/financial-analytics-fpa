USE Portfolio_FPA;
GO
/* 1. Conciliacao mensal de faturamento: esperado diferenca zero. */
WITH Fat AS (
 SELECT YEAR(data_emissao) ano, MONTH(data_emissao) mes,id_produto,
 SUM(receita_bruta) receita_bruta,SUM(deducoes) deducoes,SUM(receita_liquida) receita_liquida
 FROM dbo.Faturas GROUP BY YEAR(data_emissao),MONTH(data_emissao),id_produto
)
SELECT r.mes,p.nome_produto,r.receita_liquida AS dre_receita_liquida,
 f.receita_liquida AS faturas_receita_liquida,
 r.receita_liquida-COALESCE(f.receita_liquida,0) AS diferenca
FROM dbo.DRE_Referencia_2026 r
JOIN dbo.Produtos p ON p.id_produto=r.id_produto
LEFT JOIN Fat f ON f.ano=r.ano AND f.mes=r.mes AND f.id_produto=r.id_produto
WHERE r.tipo='Realizado'
ORDER BY r.mes,p.nome_produto;
GO
/* 2. Contas a receber: em aberto nao significa divergencia. */
WITH Rec AS (SELECT id_titulo,SUM(valor_recebido) recebido FROM dbo.Recebimentos GROUP BY id_titulo)
SELECT t.id_titulo,t.vencimento,t.valor_original,COALESCE(r.recebido,0) recebido,
 t.valor_original-COALESCE(r.recebido,0) saldo_em_aberto
FROM dbo.TitulosReceber t LEFT JOIN Rec r ON r.id_titulo=t.id_titulo
ORDER BY t.vencimento;
GO
/* 3. Desvio de EBITDA orcado x realizado, meses comparaveis. */
SELECT o.mes,o.id_produto,o.ebitda EBITDA_orcado,a.ebitda EBITDA_realizado,
 a.ebitda-o.ebitda AS desvio_ebitda,
 a.receita_liquida-o.receita_liquida AS desvio_receita_liquida,
 a.cpv-o.cpv AS desvio_cpv,
 a.despesas_operacionais-o.despesas_operacionais AS desvio_despesas
FROM dbo.DRE_Referencia_2026 o
JOIN dbo.DRE_Referencia_2026 a ON a.ano=o.ano AND a.mes=o.mes AND a.id_produto=o.id_produto AND a.tipo='Realizado'
WHERE o.tipo='Orcado' ORDER BY o.mes,o.id_produto;
GO
