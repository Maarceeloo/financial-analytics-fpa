"""Gera dados sintéticos reprodutíveis, preservando os totais da base FP&A original."""
from pathlib import Path
import csv, random, calendar, json
from datetime import date, timedelta
from decimal import Decimal
R=Path(__file__).resolve().parents[1]; RAW=R/'data'/'raw'; RAW.mkdir(parents=True,exist_ok=True)
SOURCE=RAW
random.seed(20261114)
def load(p):
 with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(name,rows):
 if not rows:return
 with open(RAW/name,'w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)));w.writeheader();w.writerows(rows)
def partition(total,n,weights=None):
 weights=weights or [random.uniform(.65,1.35) for _ in range(n)]
 den=sum(weights);vals=[int(total*w/den) for w in weights];vals[-1]+=total-sum(vals);return vals
hist=load(SOURCE/'fonte_original_historica.csv'); base=load(SOURCE/'fonte_original_2026.csv')
for r in hist+base:
 for k in ['Receita bruta','Deducoes','Custos','Despesas operacionais','Depreciacao','Resultado financeiro','Tributos']:
  r[k]=int(r[k])
products=[{'id_produto':i+1,'nome_produto':n,'categoria':'Alimentos' if i<2 else 'Bebidas'} for i,n in enumerate(['Aveia Tradicional','Granola Premium','Bebida Vegetal'])]
ids={p['nome_produto']:p['id_produto'] for p in products}
# Linhas mensais de referência: fonte de verdade para valores orçados e realizados.
ref=[];drivers=[]; invoices=[];receivables=[];receipts=[];costs=[];expenses=[];payables=[];payments=[]; exceptions=[]
for r in base:
 month=int(r['Mes']);pid=ids[r['Linha']];typ=r['Tipo']; net=r['Receita bruta']+r['Deducoes'];ebitda=net+r['Custos']+r['Despesas operacionais'];profit=ebitda+r['Depreciacao']+r['Resultado financeiro']+r['Tributos']
 ref.append({'ano':2026,'mes':month,'id_produto':pid,'tipo':typ,'receita_bruta':r['Receita bruta'],'deducoes':r['Deducoes'],'cpv':r['Custos'],'despesas_operacionais':r['Despesas operacionais'],'depreciacao':r['Depreciacao'],'resultado_financeiro':r['Resultado financeiro'],'tributos_resultado':r['Tributos'],'receita_liquida':net,'ebitda':ebitda,'lucro_liquido':profit})
 # Volume e preco sao premissas sinteticas derivadas de totais agregados, NAO observacoes reais.
 qty=max(100,int(r['Receita bruta']/({1:19,2:34,3:52}[pid]*(1+.007*month))))
 drivers.append({'ano':2026,'mes':month,'id_produto':pid,'tipo':typ,'quantidade':qty,'preco_medio_bruto':round(r['Receita bruta']/qty,6),'custo_unitario':round(-r['Custos']/qty,6),'receita_bruta':r['Receita bruta'],'cpv':r['Custos']})
 if typ!='Realizado':continue
 # Transacoes sinteticas reconciliadas exatamente com a referencia em moeda inteira.
 gross=partition(r['Receita bruta'],8);ded=partition(-r['Deducoes'],8);cpv=partition(-r['Custos'],8)
 for j,(g,d,c) in enumerate(zip(gross,ded,cpv),1):
  inv=f'NF-{month:02d}-{pid:02d}-{j:02d}';day=min(3+j*3,28);dt=date(2026,month,day);due=dt+timedelta(days=30+(j%3)*15)
  invoices.append({'id_documento':inv,'id_produto':pid,'data_emissao':dt.isoformat(),'competencia':f'2026-{month:02d}','receita_bruta':g,'deducoes':-d,'receita_liquida':g-d,'situacao':'Emitida'})
  receivables.append({'id_titulo':f'T-{inv}','id_documento':inv,'vencimento':due.isoformat(),'valor_original':g-d})
  # Ate agosto: recebimento total/parcial ou em aberto; parte recebida pode ser apos competencia.
  if j%5!=0:
   paid=g-d if j%4!=0 else round((g-d)*.6)
   rdate=due+timedelta(days=7 if j%6==0 else -2)
   if rdate<=date(2026,8,31):receipts.append({'id_recebimento':f'R-{inv}','id_titulo':f'T-{inv}','data_recebimento':rdate.isoformat(),'valor_recebido':paid})
  costs.append({'id_custo':f'C-{inv}','id_produto':pid,'competencia':f'2026-{month:02d}','id_documento':inv,'tipo_custo':'CPV','valor':-c})
  payables.append({'id_obrigacao':f'P-{inv}','id_custo':f'C-{inv}','vencimento':(dt+timedelta(days=35)).isoformat(),'valor_original':c})
  if j%4!=0:
   pd=dt+timedelta(days=30)
   if pd<=date(2026,8,31):payments.append({'id_pagamento':f'PG-{inv}','id_obrigacao':f'P-{inv}','data_pagamento':pd.isoformat(),'valor_pago':c})
 # Despesas mensais; mantidas separadas de custos de produto.
 expenses.append({'id_despesa':f'D-{month:02d}-{pid:02d}','id_produto':pid,'competencia':f'2026-{month:02d}','categoria':'Operacionais','valor':r['Despesas operacionais']})
# Erros propositais APENAS em arquivo de staging: a base oficial nao tem duplicatas.
for src in [invoices[5],invoices[19]]:
 exceptions.append({**src,'tipo_erro':'DUPLICIDADE_DOCUMENTO'})
exceptions.append({**invoices[9],'id_documento':'NF-SEM-TITULO','tipo_erro':'DOCUMENTO_SEM_TITULO'})
for n,rows in [('produtos.csv',products),('dre_historica.csv',hist),('dre_referencia_2026.csv',ref),('direcionadores_2026.csv',drivers),('faturas_realizado.csv',invoices),('titulos_receber.csv',receivables),('recebimentos.csv',receipts),('custos_realizado.csv',costs),('despesas_realizado.csv',expenses),('titulos_pagar.csv',payables),('pagamentos.csv',payments),('faturas_staging_erros.csv',invoices+exceptions)]:save(n,rows)
# Testes fortes de reconciliacao, integridade e cobertura.
from collections import defaultdict
agg=defaultdict(lambda:[0,0]); ca=defaultdict(int); da=defaultdict(int)
for x in invoices:
 k=(int(x['competencia'][-2:]),int(x['id_produto']));agg[k][0]+=x['receita_bruta'];agg[k][1]+=x['deducoes']
for x in costs:ca[(int(x['competencia'][-2:]),int(x['id_produto']))]+=x['valor']
for x in expenses:da[(int(x['competencia'][-2:]),int(x['id_produto']))]+=x['valor']
for x in ref:
 if x['tipo']=='Realizado':
  k=(x['mes'],x['id_produto']);assert agg[k]==[x['receita_bruta'],x['deducoes']],('fatura',k)
  assert ca[k]==x['cpv'] and da[k]==x['despesas_operacionais'],('custos',k)
  assert x['ebitda']==x['receita_liquida']+x['cpv']+x['despesas_operacionais']
assert len(ref)==60 and len(hist)==9 and len(invoices)==192
assert len(set(x['id_documento'] for x in invoices))==len(invoices)
assert len(set(x['id_titulo'] for x in receivables))==len(receivables)
assert all(x['valor_recebido']>0 for x in receipts)
# Analise de cobertura: receivables nao equivalem a vendas recebidas; fluxos por data.
checks={'historico_registros':len(hist),'referencia_2026_registros':len(ref),'orcado_2026':sum(x['tipo']=='Orcado' for x in ref),'realizado_2026':sum(x['tipo']=='Realizado' for x in ref),'faturas':len(invoices),'titulos_receber':len(receivables),'recebimentos':len(receipts),'custos':len(costs),'despesas':len(expenses),'erros_injetados_staging':len(exceptions),'conciliacao_faturas_dre':'PASS','conciliacao_custos_dre':'PASS','conciliacao_despesas_dre':'PASS','unicidade_faturas_oficiais':'PASS','limite_dados':'Volumes/precos reconstruidos sinteticamente; price-volume-mix nao comprova causas reais.','caixa':'Dados de titulos e pagamentos sinteticos, sem saldos bancarios de abertura; fluxo de caixa contabilmente completo nao validado.'}
(R/'docs'/'relatorio_validacao.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(checks,ensure_ascii=False,indent=2))
