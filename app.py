import csv, io
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill
from pydantic import BaseModel, Field
from engine import analyse, ROOT, FIELDS, FAMILIES

app=FastAPI(title='VoltPlan • PFE',version='0.1')
app.add_middleware(TrustedHostMiddleware, allowed_hosts=['127.0.0.1','localhost','testserver'])

class Study(BaseModel):
    text:str=Field(max_length=120000)
    voltage:float=230

class Export(Study):
    decisions:list[str]
    approved:bool
    proposals:list[str]

@app.get('/demo.csv')
def demo():
    return Response((ROOT/'data/demo.csv').read_bytes(),media_type='text/csv')

@app.post('/analyse')
def compute(s:Study):
    try: return analyse(s.text,s.voltage)
    except (ValueError,csv.Error) as e: raise HTTPException(422,str(e))

@app.post('/export')
def report(s:Export):
    result=compute(s)
    rows=result['rows']
    if s.proposals!=[r['proposal'] for r in rows]:
        raise HTTPException(409,'Proposition recalculée différente. Relancer et revoir les phases.')
    if len(s.decisions)!=len(rows) or any(x and x not in FAMILIES for x in s.decisions):
        raise HTTPException(422,'Revue invalide.')
    if s.approved and not all(s.decisions):
        raise HTTPException(422,'Revue des familles incomplète.')
    wb=Workbook()
    ws=wb.active
    ws.title='Synthèse'
    ws.append(['Tableau','P demandée W','L1 A','L2 A','L3 A','L1 projet A','L2 projet A','L3 projet A','Mouvements','Solveur'])
    for p in result['panels']:
        ws.append([p['name'],p['watts'],*p['before'],*p['after'],p['changes'],p['status']])
    ws=wb.create_sheet('Départs')
    ws.append([*FIELDS,'W demandés','A par phase','Proposition','IA','Score sur 100','Famille retenue','Exemple voisin'])
    for r,d in zip(rows,s.decisions):
        ws.append([*[r[x] for x in FIELDS],r['watts'],r['amp'],r['proposal'],r['suggestion'] or 'Abstention',r['score'],d or 'À revoir',r['example']])
    ws=wb.create_sheet('Hypothèses')
    for item in [('Statut','Revue utilisateur déclarée' if s.approved else 'Brouillon'),('Horodatage UTC',datetime.now(timezone.utc).isoformat()),
        ('Tension simple V',s.voltage),('Puissance','P = quantité × W absorbés × k'),('Courant efficace','I = P / (U simple × FP × nombre de phases)'),
        ('Modèle','Somme des modules, 3P équilibré, sinusoïdal. Hors neutre et harmoniques.'),
        ('Classification','TF-IDF et régression logistique sur libellés synthétiques. Score non calibré.'),
        ('Limite','Pré-étude uniquement. Pas de visa, de choix de protection ni de consigne de câblage.')]:
        ws.append(item)
    for ws in wb:
        ws.freeze_panes='B2'
        if ws.title!='Hypothèses': ws.auto_filter.ref=ws.dimensions
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width=max(14,max(len(str(c.value)) for c in col)+3)
            for cell in col:
                if isinstance(cell.value,float): cell.number_format='0.000'
                if cell.row==1:
                    cell.fill=PatternFill('solid',fgColor='12344A')
                    cell.font=Font(color='FFFFFF',bold=True)
    out=io.BytesIO()
    wb.save(out)
    return Response(out.getvalue(),media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

app.mount('/',StaticFiles(directory=ROOT/'static',html=True),name='interface')
