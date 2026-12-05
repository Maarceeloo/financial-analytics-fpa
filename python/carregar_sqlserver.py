"""Carga de homologacao SQL Server; nao usar em producao. Requer pip install pyodbc e ODBC Driver 17/18."""
import argparse,csv,datetime,decimal,json,os,sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
MAP=[('Produtos','raw/produtos.csv'),('DRE_Referencia_2026','raw/dre_referencia_2026.csv'),('Faturas','raw/faturas_realizado.csv'),('TitulosReceber','raw/titulos_receber.csv'),('Recebimentos','raw/recebimentos.csv'),('Custos','raw/custos_realizado.csv'),('Despesas','raw/despesas_realizado.csv'),('TitulosPagar','raw/titulos_pagar.csv'),('Pagamentos','raw/pagamentos.csv'),('PVM_Receita_Liquida','derived/pvm_receita_liquida.csv'),('Aging_Titulos','derived/aging_titulos.csv'),('Movimentos_Caixa_Modelados','derived/movimentos_caixa_modelados.csv'),('Fluxo_Caixa_Modelado','derived/fluxo_caixa_modelado.csv'),('Forecast_Contas','derived/forecast_contas.csv'),('Forecast_DRE','derived/forecast_dre.csv'),('Forecast_Caixa','derived/forecast_caixa.csv')]
# As colunas CSV sao alinhadas a definicao de cada tabela; ordem das colunas obtida do cabeçalho.
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--server',default=r'localhost\SQLEXPRESS');ap.add_argument('--database',default='Portfolio_FPA');ap.add_argument('--driver',default='ODBC Driver 18 for SQL Server');ap.add_argument('--trusted',action='store_true',help='Usar autenticacao integrada Windows');ap.add_argument('--user');ap.add_argument('--password');ap.add_argument('--encrypt',choices=['yes','no'],default='yes');ap.add_argument('--trust-certificate',choices=['yes','no'],default='yes');ap.add_argument('--dry-run',action='store_true',help='Confere arquivos sem conectar');ap.add_argument('--somente-caixa',action='store_true');args=ap.parse_args()
 if not args.dry_run and not args.trusted and not args.user: ap.error('Informe --trusted ou --user e --password')
 tables=[]
 for table,rel in MAP:
  if args.somente_caixa and table not in ('Movimentos_Caixa_Modelados','Fluxo_Caixa_Modelado','Forecast_Caixa'):continue
  file=BASE/'data'/rel
  with file.open(encoding='utf-8-sig',newline='') as f:
   reader=csv.DictReader(f);headers=reader.fieldnames or [];rows=list(reader)
  if not rows or not headers: raise ValueError(f'Arquivo vazio: {file}')
  if any(any(row.get(c) is None or row.get(c)=='' for c in headers) for row in rows): raise ValueError(f'Campo vazio em {file}')
  tables.append((table,headers,rows))
  print(f'{table}: {len(rows)} linhas / {len(headers)} colunas')
 if args.dry_run:
  print('DRY RUN OK: arquivos presentes e preenchidos. Nao verifica SQL Server.');return
 import pyodbc
 auth='Trusted_Connection=yes;' if args.trusted else f'UID={args.user};PWD={args.password};'
 cs=f'DRIVER={{{args.driver}}};SERVER={args.server};DATABASE={args.database};Encrypt={args.encrypt};TrustServerCertificate={args.trust_certificate};'+auth
 conn=pyodbc.connect(cs,autocommit=False)
 try:
  cur=conn.cursor()
  # Recarrega na ordem de dependencias invertida. Transacao atomica: rollback em falha.
  for table,_,_ in reversed(tables):cur.execute(f'DELETE FROM dbo.[{table}]')
  for table,headers,rows in tables:
   quoted=','.join('['+h+']' for h in headers);q=','.join('?' for _ in headers)
   statement=f'INSERT INTO dbo.[{table}] ({quoted}) VALUES ({q})'
   data=[tuple(None if r[h]=='' else r[h] for h in headers) for r in rows]
   cur.executemany(statement,data)
   count=cur.execute(f'SELECT COUNT(*) FROM dbo.[{table}]').fetchone()[0]
   if count!=len(rows):raise AssertionError(f'Contagem incorreta em {table}: {count} != {len(rows)}')
  for table,field in [('PVM_Receita_Liquida','desvio_total-(efeito_volume+efeito_mix+efeito_preco_liquido)'),('Fluxo_Caixa_Modelado','saldo_final-(saldo_inicial+entradas-saidas)'),('Aging_Titulos','valor_original-liquidado_ate_corte-saldo_aberto'),('Forecast_Caixa','saldo_final-(saldo_inicial+entradas-saidas)')]:
   err=cur.execute(f'SELECT COALESCE(MAX(ABS({field})),0) FROM dbo.[{table}]').fetchone()[0]
   if abs(decimal.Decimal(str(err)))>decimal.Decimal('0.01'):raise AssertionError(f'Falha conciliacao {table}: {err}')
  conn.commit();print('CARGA SQL CONCLUIDA E VALIDADA:',sum(len(r) for _,_,r in tables),'linhas')
 except Exception:
  conn.rollback();raise
 finally:conn.close()
if __name__=='__main__':main()
