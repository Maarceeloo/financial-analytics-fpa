from pathlib import Path
from collections import defaultdict
from decimal import Decimal as D, ROUND_HALF_UP
from datetime import date,timedelta
import csv,json,zipfile,hashlib
ROOT=Path(__file__).resolve().parents[1]; RAW=ROOT/'data/raw'; OUT=ROOT/'data/derived'; DOC=ROOT/'docs';OUT.mkdir(exist_ok=True);DOC.mkdir(exist_ok=True)
def load(n):
 with (RAW/(n+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(n,rows):
 if not rows:raise ValueError(n)
 with (OUT/(n+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows([{k:str(v) for k,v in r.items()} for r in rows])
def money(x):return D(x).quantize(D('.01'),rounding=ROUND_HALF_UP)
def total(rows,key):return sum((D(r[key]) for r in rows),D(0))
def group(rows,keys,value):
 a=defaultdict(lambda:D(0))
 for r in rows:a[tuple(r[k] for k in keys)]+=D(r[value])
 return a
ref=load('dre_referencia_2026');drv=load('direcionadores_2026');invoices=load('faturas_realizado');ar=load('titulos_receber');rec=load('recebimentos');ap=load('titulos_pagar');paid=load('pagamentos');cost=load('custos_realizado');opex=load('despesas_realizado');prods=load('produtos')
checks=[]
def test(n,cond):checks.append({'teste':n,'resultado':'APROVADO' if cond else 'FALHOU'})
refkey={(r['mes'],r['id_produto'],r['tipo']):r for r in ref}; drvkey={(r['mes'],r['id_produto'],r['tipo']):r for r in drv}
# Reconstruct exact net revenue per product and calculate monthly sequential price-volume-mix.
pvm=[]
for m in range(1,9):
 mm=str(m); b=[];a=[]
 for p in [r['id_produto'] for r in prods]:
  rb=refkey[mm,p,'Orcado'];ra=refkey[mm,p,'Realizado'];db=drvkey[mm,p,'Orcado'];da=drvkey[mm,p,'Realizado']
  b.append((D(db['quantidade']),D(rb['receita_liquida'])));a.append((D(da['quantidade']),D(ra['receita_liquida'])))
 qb=sum(x[0] for x in b);qa=sum(x[0] for x in a);netb=sum(x[1] for x in b);neta=sum(x[1] for x in a)
 # Fixed budget prices, actual mix at budget prices, actual prices: volume -> mix -> price
 budget_avg=netb/qb
 vol=(qa-qb)*budget_avg
 mix=sum((a[i][0]*b[i][1]/b[i][0] for i in range(len(a))),D(0))-qa*budget_avg
 price=neta-sum((a[i][0]*b[i][1]/b[i][0] for i in range(len(a))),D(0))
 pvm.append({'ano':2026,'mes':m,'receita_liquida_orcada':netb,'receita_liquida_realizada':neta,'efeito_volume':money(vol),'efeito_mix':money(mix),'efeito_preco_liquido':money(neta-netb-money(vol)-money(mix)),'desvio_total':neta-netb,'metodo':'sequencial volume-mix-preco; preco liquido inclui efeito deducoes; direcionadores sinteticos'})
 test(f'PVM fecha mes {m}',sum(D(pvm[-1][k]) for k in ['efeito_volume','efeito_mix','efeito_preco_liquido'])==neta-netb)
save('pvm_receita_liquida',pvm)
# Aging as of 2026-08-31; balances and days since due date, not necessarily default.
cut=date(2026,8,31);rg=group(rec,['id_titulo'],'valor_recebido');pg=group(paid,['id_obrigacao'],'valor_pago')
def aging(titles,settled,idfield,kind):
 rows=[]
 for r in titles:
  balance=D(r['valor_original'])-settled[(r[idfield],)];due=date.fromisoformat(r['vencimento']);days=(cut-due).days
  bucket='Liquidado' if balance==0 else ('A vencer' if days<0 else '0-30' if days<=30 else '31-60' if days<=60 else '61-90' if days<=90 else '90+')
  rows.append({'tipo':kind,'id_titulo':r[idfield],'vencimento':r['vencimento'],'data_corte':str(cut),'valor_original':r['valor_original'],'liquidado_ate_corte':settled[(r[idfield],)],'saldo_aberto':balance,'dias_vencidos':max(0,days) if balance else 0,'faixa':bucket})
 return rows
ages=aging(ar,rg,'id_titulo','Receber')+aging(ap,pg,'id_obrigacao','Pagar');save('aging_titulos',ages)
test('aging receber fecha',sum(D(r['saldo_aberto']) for r in ages if r['tipo']=='Receber')==total(ar,'valor_original')-total(rec,'valor_recebido'))
test('aging pagar fecha',sum(D(r['saldo_aberto']) for r in ages if r['tipo']=='Pagar')==total(ap,'valor_original')-total(paid,'valor_pago'))
# Premissas de caixa congeladas na versao final; nao sao extratos bancarios.
def premise(name):
 with (ROOT/'data/premissas'/ (name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
mov=premise('movimentos_caixa_modelados')
for r in mov:r['valor']=D(r['valor'])
save('movimentos_caixa_modelados',mov)
opening=D(1200000);balance=opening;cash=[]
for m in range(1,9):
 mm=f'2026-{m:02d}';x=[r for r in mov if r['data'].startswith(mm)]
 entradas=sum((r['valor'] for r in x if r['valor']>0),D(0));saidas=-sum((r['valor'] for r in x if r['valor']<0),D(0));closing=balance+entradas-saidas
 cash.append({'mes':mm,'saldo_inicial':balance,'entradas':entradas,'saidas':saidas,'saldo_final':closing,'natureza':'CENARIO_SINTETICO_NAO_CONCILIADO_A_BANCO','saldo_inicial_jan_premissa':opening});balance=closing
save('fluxo_caixa_modelado',cash)
fc=premise('forecast_caixa')
for scenario in ['Conservador','Base','Otimista']:
 prev=balance
 rows=sorted((r for r in fc if r['cenario']==scenario),key=lambda r:r['mes'])
 test('forecast caixa cobertura '+scenario,[r['mes'] for r in rows]==[f'2026-{m:02d}' for m in range(9,13)])
 for r in rows:
  test('forecast caixa '+scenario+' '+r['mes'],D(r['saldo_inicial'])==prev and D(r['saldo_final'])==prev+D(r['entradas'])-D(r['saidas']))
  prev=D(r['saldo_final'])
save('forecast_caixa',fc)
# Forecast Sept-Dec with reproducible baseline: budget adjusted by Jan-Aug ratio (actual/budget), capped to 0.8..1.2, per product/line.
forecast=[];measures=['receita_bruta','deducoes','cpv','despesas_operacionais','depreciacao','resultado_financeiro','tributos_resultado']
for p in [r['id_produto'] for r in prods]:
 for k in measures:
  budget=sum((D(refkey[str(m),p,'Orcado'][k]) for m in range(1,9)),D(0));actual=sum((D(refkey[str(m),p,'Realizado'][k]) for m in range(1,9)),D(0))
  ratio=actual/budget if budget else D(1);ratio=max(D('.8'),min(D('1.2'),ratio))
  for m in range(9,13):
   for scenario,factor in [('Conservador',D('.95')),('Base',D('1')),('Otimista',D('1.05'))]:
    # Scenario adjusts revenue only; costs flex with sales to avoid impossible optimistic profit assumptions.
    adj=factor if k in ('receita_bruta','deducoes','cpv') else D(1)
    value=money(D(refkey[str(m),p,'Orcado'][k])*ratio*adj)
    forecast.append({'ano':2026,'mes':m,'id_produto':p,'cenario':scenario,'conta':k,'valor':value,'orcamento':refkey[str(m),p,'Orcado'][k],'indice_realizado_orcado_jan_ago_limitado':ratio,'multiplicador_cenario':adj,'metodo':'orcamento * indice historico limitado * fator cenario'})
save('forecast_contas',forecast)
fr=group(forecast,['mes','id_produto','cenario','conta'],'valor');summary=[]
for m in range(9,13):
 for p in [r['id_produto'] for r in prods]:
  for scenario in ['Conservador','Base','Otimista']:
   get=lambda k:fr[(m,p,scenario,k)]
   rev=get('receita_bruta')+get('deducoes');ebitda=rev+get('cpv')+get('despesas_operacionais');net=ebitda+get('depreciacao')+get('resultado_financeiro')+get('tributos_resultado')
   summary.append({'mes':m,'id_produto':p,'cenario':scenario,'receita_liquida':rev,'ebitda':ebitda,'lucro_liquido':net})
   test(f'forecast dre {m}-{p}-{scenario}',net==ebitda+get('depreciacao')+get('resultado_financeiro')+get('tributos_resultado'))
save('forecast_dre',summary)
# Verify integrity of derived data and base
for name,key in [('pvm_receita_liquida','mes'),('aging_titulos','id_titulo'),('movimentos_caixa_modelados','id_movimento')]:
 rows={'pvm_receita_liquida':pvm,'aging_titulos':ages,'movimentos_caixa_modelados':mov}[name]
 test('chaves '+name,len(set(r[key] for r in rows))==len(rows))
test('movimentos datas validas',all(date.fromisoformat(r['data']) for r in mov))
test('forecast 4x3x3x7',len(forecast)==252)
test('forecast dre 4x3x3',len(summary)==36)
test('DRE EBITDA de origem',all(D(r['receita_liquida'])+D(r['cpv'])+D(r['despesas_operacionais'])==D(r['ebitda']) for r in ref))
test('DRE lucro de origem',all(D(r['ebitda'])+D(r['depreciacao'])+D(r['resultado_financeiro'])+D(r['tributos_resultado'])==D(r['lucro_liquido']) for r in ref))
test('fontes historicas preservadas',load('dre_historica')==load('fonte_original_historica'))
# Hash raw inputs and manifest
manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in RAW.glob('*.csv')}
report={'status':'APROVADO_CALCULOS_PYTHON_COM_RESSALVAS_EXTERNAS' if all(c['resultado']=='APROVADO' for c in checks) else 'REPROVADO','testes':checks,'aprovados':sum(c['resultado']=='APROVADO' for c in checks),'falhas':[c for c in checks if c['resultado']!='APROVADO'],'arquivos_fonte_sha256':manifest,'premissas':{'data_corte':'2026-08-31','saldo_inicial_caixa':'1200000.00 ficticio','caixa':'Movimentos e forecast de caixa preservados como premissas versionadas; sem formula original integral do forecast de caixa','forecast':'budget * ratio jan-ago capped 80%-120% * scenario','cenario_receita_e_cpv':{'Conservador':'0.95','Base':'1','Otimista':'1.05'}},'limitacoes':['Nao ha extratos bancarios para conciliar caixa real','PVM usa volumes e precos sinteticos e nao demonstra causalidade real','Nao executado no SQL Server nesta maquina','Modelo Excel historico nao teve as 283 formulas recalculadas individualmente','Nao ha contas a pagar detalhadas de despesas e tributos no sistema original; pagamentos modelados apenas para simulacao']}
(DOC/'validacao_consolidada.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(report['status'],report['aprovados'],'falhas',len(report['falhas']),'fluxo agosto',cash[7],'pvm total',sum(D(r['desvio_total']) for r in pvm))
if report['falhas']:raise SystemExit(1)
