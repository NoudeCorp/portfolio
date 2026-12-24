"""Teste em lote com dados fictícios.

Gera 200 relatórios em PDF (150 em português e 50 em inglês), roda o programa e
compara cada célula da planilha com o valor esperado, calculado à parte.
Requer: openpyxl, pdfplumber, reportlab e LibreOffice (para recalcular as fórmulas).
"""
import random, shutil, subprocess, sys, tempfile
from decimal import Decimal as D, ROUND_HALF_UP
from datetime import date, timedelta
from pathlib import Path
import openpyxl
from reportlab.pdfgen import canvas
SRC=Path(__file__).resolve().parents[1]; W=Path(tempfile.gettempdir())/'preencher-nf-lote'; shutil.rmtree(W,ignore_errors=True)
(W/'PDFs').mkdir(parents=True); shutil.copy(SRC/'preencher_nf.py',W)
random.seed(2030); q=lambda x:x.quantize(D('0.01'),ROUND_HALF_UP)
f=lambda v:f'{v:,.2f}'.replace(',','X').replace('.',',').replace('X','.')
wb=openpyxl.load_workbook(SRC/'CONTROLE NF EXEMPLO.xlsx'); ws=wb.active
head=[c.value for c in ws[1]]; tg=ws['G4'].value; tp=ws['P4'].value
ws.delete_rows(2,50); N=200
for i in range(N):
    r=i+2; ws.cell(r,4,2000+i); ws.cell(r,6,0); ws.cell(r,7,tg.replace('4',str(r))); 
    ws.cell(r,16,f'=IF(H{r}>0,(F{r}-H{r}+I{r}+J{r}+K{r}+L{r}+M{r}+N{r}-O{r}),(F{r}+G{r}+I{r}+J{r}+K{r}+L{r}+M{r}+N{r}-O{r}))')
wb.save(W/'CONTROLE NF EXEMPLO.xlsx')
def pdf(p,L):
    c=canvas.Canvas(str(p)); y=800; c.setFont('Helvetica',9)
    for l in L:
        if y<50: c.showPage(); c.setFont('Helvetica',9); y=800
        c.drawString(40,y,l); y-=13
    c.save()
exp={}; kinds={'pt':0,'en':0,'ret':0,'fed':0}
for i in range(N):
    en=i%4==3; kinds['en' if en else 'pt']+=1
    n=2000+i; d0=date(2030,1,1)+timedelta(random.randint(0,300)); L=[]; col={}; tot=D(0)
    def add(sec,cod,nome,qt,v,c,d):
        global tot
        t=q(v*qt); L.append(f'{sec+" " if sec else ""}{d:%d/%m/%y} {cod} - {nome} {qt} {f(v)} {f(t)}'); tot+=t
        if c: col[c]=col.get(c,D(0))+t
    nights=random.choice([0,1,2,3,7,35]) if i%10 else 1
    dv=D(random.randint(15000,180000))/100
    for k in range(nights): add('Diária' if k==0 else '',9900,'Diária',1,dv,'F',d0+timedelta(k))
    for sec,cod,nome,c,lo,hi in [('Estacionamento',2,'Estacionamento','I',2000,6000),('Receita Diversas',8,'RECEITAS DIVERSAS','J',500,250000),('Day-Use',5,'Day-Use','K',5000,30000),('Taxa de Turismo',3,'Taxa de Turismo','L',300,900),('Salão',12,'Aluguel de Salão','M',50000,500000),('Equip.',13,'Equipamentos','N',5000,90000),('Frigobar',24,'AGUA COM GAS 500ML',None,400,900),('Lavanderia',30,'Lavanderia',None,1000,9000)]:
        if random.random()<.4: add(sec,cod,nome,random.randint(1,4),D(random.randint(lo,hi))/100,c,d0)
    if not L: add('Diária',9900,'Diária',1,dv,'F',d0)
    base=col.get('F',D(0))+col.get('K',D(0)); iss=q(base*D('0.02')); ret=base>0 and i%9==4; fed=ret and i%2==0
    ei=D(0); re=D(0)
    H=['DOCUMENTO FICTICIO',f'{"Closing account report" if en else "Relatório de fechamento de conta"}',f'HÓSPEDE {i} {"Closing number" if en else "Fechamento número"} {n}',f'{"Closing Date" if en else "Data de Fechamento"} {d0:%d/%m/%y} 11:00',f'{"Reservation" if en else "Reserva"} {7000+i}']
    T=[]
    if base>0:
        T=['Rates Calculation Total (R$)' if en else 'Taxas Cálculo Total (R$)',f'1 - ISS Bruto {f(iss)}']; tot+=iss
    T.append(f'{"Withheld Taxes(R$) Total of entries" if en else "Impostos Retidos(R$) Total de lançamentos"} (+) {f(tot)}')
    if ret:
        kinds['ret']+=1; T.append(f'ISSQN {f(iss)}'); re=iss
        if fed: v=q(base*D('0.015')); T.append(f'IRRF {f(v)}'); re+=v; kinds['fed']+=1
    T+= [f'{"Discount" if en else "Desconto"} (-) 0,00',f'{"Withheld Taxes" if en else "Impostos Retidos"} (-) {f(re)}',f'{"Net Total" if en else "Total líquido"} (R$) {f(tot-re)}']
    pdf(W/'PDFs'/f'{n}.pdf',H+L+T)
    e={c:float(v) for c,v in col.items()}; e['E']=7000+i; e['G']=0.0 if ret else float(iss); e['H']=float(iss) if ret else 0.0
    x=sum(col.values(),D(0)); e['P']=float(x-iss if ret else x+iss); exp[n]=e
# casos de erro
pdf(W/'PDFs'/'z1_repetido.pdf',['Relatório de fechamento de conta','Fechamento número 2000','Reserva 1','Diária 01/01/30 9900 - Diária 1 9,99 9,99'])
pdf(W/'PDFs'/'z2_inexistente.pdf',['Fechamento número 9999','Reserva 1'])
pdf(W/'PDFs'/'z3_outro.pdf',['Nota qualquer']); (W/'PDFs'/'z4_corrompido.pdf').write_bytes(b'%PDF-1.4 lixo')
o=subprocess.run([sys.executable,'preencher_nf.py','--sim','--ordem','nome','--data','24/12/2030'],cwd=W,capture_output=True,text=True)
print(o.stdout[o.stdout.index('RESUMO'):][:900],o.stderr[-500:]); (W/'log.txt').write_text(o.stdout)
subprocess.run(['soffice','--headless','--convert-to','xlsx','--outdir',str(W/'calc'),str(W/'CONTROLE NF EXEMPLO.xlsx')],capture_output=True)
v=openpyxl.load_workbook(W/'calc'/'CONTROLE NF EXEMPLO.xlsx',data_only=True).active
bad=[];cells=0
for i in range(N):
    r=i+2; e=exp[2000+i]
    for c in 'EFGHIJKLMNP':
        cells+=1; a=v[f'{c}{r}'].value or 0
        if abs(float(a)-e.get(c,0))>0.0051: bad.append((2000+i,c,a,e.get(c,0)))
print(kinds,'celulas',cells,'erradas',len(bad),'pdfs com erro',len({b[0] for b in bad})); print(bad[:15])
b=(W/'CONTROLE NF EXEMPLO.xlsx').read_bytes()
o=subprocess.run([sys.executable,'preencher_nf.py','--sim','--ordem','nome'],cwd=W,capture_output=True,text=True); print('2a vez:',o.stdout.strip().splitlines()[-1], b==(W/'CONTROLE NF EXEMPLO.xlsx').read_bytes())
print('avisos falsos/dif:',(W/'log.txt').read_text().count('ATENÇÃO'),'soma nao bate:',(W/'log.txt').read_text().count('não bate'))
