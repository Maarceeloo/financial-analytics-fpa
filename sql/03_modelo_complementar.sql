/* Executar DEPOIS de 01_estrutura.sql. Tabelas derivadas e cenarios: nao representam extrato bancario real. */
USE Portfolio_FPA;
GO
IF OBJECT_ID('dbo.PVM_Receita_Liquida','U') IS NULL
CREATE TABLE dbo.PVM_Receita_Liquida(
 ano int NOT NULL,mes int NOT NULL,receita_liquida_orcada decimal(18,2) NOT NULL,receita_liquida_realizada decimal(18,2) NOT NULL,
 efeito_volume decimal(18,2) NOT NULL,efeito_mix decimal(18,2) NOT NULL,efeito_preco_liquido decimal(18,2) NOT NULL,desvio_total decimal(18,2) NOT NULL,
 metodo nvarchar(300) NOT NULL,CONSTRAINT PK_PVM PRIMARY KEY(ano,mes),CONSTRAINT CK_PVM_FECHAMENTO CHECK (efeito_volume+efeito_mix+efeito_preco_liquido=desvio_total),CONSTRAINT CK_PVM_RECEITA CHECK (receita_liquida_realizada-receita_liquida_orcada=desvio_total));
IF OBJECT_ID('dbo.Aging_Titulos','U') IS NULL
CREATE TABLE dbo.Aging_Titulos(tipo varchar(10) NOT NULL,id_titulo varchar(50) NOT NULL,vencimento date NOT NULL,data_corte date NOT NULL,
 valor_original decimal(18,2) NOT NULL,liquidado_ate_corte decimal(18,2) NOT NULL,saldo_aberto decimal(18,2) NOT NULL,dias_vencidos int NOT NULL,faixa varchar(20) NOT NULL,
 CONSTRAINT PK_Aging PRIMARY KEY(tipo,id_titulo,data_corte),CONSTRAINT CK_Aging_Saldo CHECK (valor_original-liquidado_ate_corte=saldo_aberto AND saldo_aberto>=0));
IF OBJECT_ID('dbo.Movimentos_Caixa_Modelados','U') IS NULL
CREATE TABLE dbo.Movimentos_Caixa_Modelados(id_movimento varchar(80) NOT NULL PRIMARY KEY,data date NOT NULL,categoria nvarchar(100) NOT NULL,origem varchar(60) NOT NULL,valor decimal(18,2) NOT NULL,natureza varchar(50) NOT NULL);
IF OBJECT_ID('dbo.Fluxo_Caixa_Modelado','U') IS NULL
CREATE TABLE dbo.Fluxo_Caixa_Modelado(mes char(7) NOT NULL PRIMARY KEY,saldo_inicial decimal(18,2) NOT NULL,entradas decimal(18,2) NOT NULL,saidas decimal(18,2) NOT NULL,saldo_final decimal(18,2) NOT NULL,natureza varchar(70) NOT NULL,saldo_inicial_jan_premissa decimal(18,2) NOT NULL,
 CONSTRAINT CK_Fluxo_Fecha CHECK(saldo_inicial+entradas-saidas=saldo_final));
IF OBJECT_ID('dbo.Forecast_Contas','U') IS NULL
CREATE TABLE dbo.Forecast_Contas(ano int NOT NULL,mes int NOT NULL,id_produto int NOT NULL,cenario varchar(20) NOT NULL,conta varchar(40) NOT NULL,
 valor decimal(18,2) NOT NULL,orcamento decimal(18,2) NOT NULL,indice_realizado_orcado_jan_ago_limitado decimal(18,8) NOT NULL,multiplicador_cenario decimal(18,8) NOT NULL,metodo nvarchar(200) NOT NULL,
 CONSTRAINT PK_Forecast_Contas PRIMARY KEY(ano,mes,id_produto,cenario,conta),CONSTRAINT FK_Forecast_Produto FOREIGN KEY(id_produto) REFERENCES dbo.Produtos(id_produto));
IF OBJECT_ID('dbo.Forecast_DRE','U') IS NULL
CREATE TABLE dbo.Forecast_DRE(mes int NOT NULL,id_produto int NOT NULL,cenario varchar(20) NOT NULL,receita_liquida decimal(18,2) NOT NULL,ebitda decimal(18,2) NOT NULL,lucro_liquido decimal(18,2) NOT NULL,
 CONSTRAINT PK_Forecast_DRE PRIMARY KEY(mes,id_produto,cenario),CONSTRAINT FK_Forecast_DRE_Produto FOREIGN KEY(id_produto) REFERENCES dbo.Produtos(id_produto));
GO
IF OBJECT_ID('dbo.Forecast_Caixa','U') IS NULL
CREATE TABLE dbo.Forecast_Caixa(mes char(7) NOT NULL, cenario varchar(20) NOT NULL,
 saldo_inicial decimal(18,2) NOT NULL, entradas decimal(18,2) NOT NULL, saidas decimal(18,2) NOT NULL,
 saldo_final decimal(18,2) NOT NULL, necessidade_caixa decimal(18,2) NOT NULL,
 CONSTRAINT PK_Forecast_Caixa PRIMARY KEY(mes,cenario),
 CONSTRAINT CK_Forecast_Caixa CHECK(saldo_final=saldo_inicial+entradas-saidas));
GO
/* Verificacoes apos importar os CSVs derivados, diferenças devem ser zero. */
SELECT mes,desvio_total-(efeito_volume+efeito_mix+efeito_preco_liquido) AS diferenca_pvm FROM dbo.PVM_Receita_Liquida;
SELECT mes,saldo_final-(saldo_inicial+entradas-saidas) AS diferenca_caixa FROM dbo.Fluxo_Caixa_Modelado;
SELECT tipo,SUM(valor_original-liquidado_ate_corte-saldo_aberto) AS diferenca_aging FROM dbo.Aging_Titulos GROUP BY tipo;
