# Guia de execução — versão final

## Para o ambiente existente

Não exclua o banco nem recarregue os dados se o PBIX já estiver funcionando. Extraia este pacote em uma pasta separada e preserve o original. Abra a pasta no VS Code. No terminal, execute:

```powershell
python python/consolidar_e_validar.py
python python/carregar_sqlserver.py --dry-run
```

Esperado: 70 testes aprovados, zero falhas e 16 tabelas reconhecidas. O dry-run não conecta ao banco. Os sete CSVs derivados reproduzem os valores do pacote entregue, inclusive caixa e forecast.

## Para reconstruir em ambiente de testes

1. Instale Python 3, SQL Server, SSMS, ODBC Driver 18 e Power BI Desktop.
2. Opcionalmente, execute `python python/build_dataset.py` para regenerar as transações sintéticas a partir das fontes originais; em seguida execute a consolidação. As premissas de caixa pertencem à base versionada e precisam ser revistas se as fontes mudarem.
3. Execute `sql/01_estrutura.sql` e `sql/03_modelo_complementar.sql` no SSMS.
4. Instale `python -m pip install -r requirements_sql.txt`.
5. Ajuste o nome da instância abaixo para seu ambiente. A carga substitui os dados das tabelas do projeto em uma transação. Não use em produção.

```powershell
python python/carregar_sqlserver.py --server "localhost\SQLEXPRESS" --database Portfolio_FPA --trusted
```

6. Execute `sql/04_verificacao_pos_carga.sql` e `sql/02_analises.sql`. Compare as contagens com `docs/contagens_esperadas.json`.
7. Abra o PBIX. Se necessário, ajuste a origem SQL em Transformar dados → Configurações da fonte de dados. Atualize e confira os indicadores do README e a navegação. Não é necessário reconstruir os visuais.

## Excel e publicação

Use `excel/FP&A_Consolidado_Validado.xlsx` para consultar as bases atualizadas. Os outros dois Excel são referências originais/de controle, não a fonte final do forecast de caixa. Antes de publicar, confirme que o PBIX não contém credenciais ou dados privados. O pacote não foi publicado automaticamente no GitHub.
