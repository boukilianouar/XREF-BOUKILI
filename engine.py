"""Calculs de pré-étude. Les prédictions ne participent jamais au dimensionnement."""
from pathlib import Path
import csv
import io
import math
import re
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parent
PHASES = ['L1','L2','L3']
FIELDS = 'tableau circuit designation quantite puissance_W fp k phase mobile'.split()
pairs = [(word, family) for family, words in csv.reader(
    (ROOT/'data/training.csv').read_text(encoding='utf8').splitlines(),delimiter=';')
    for word in words.split('|')]
vec = TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),strip_accents='unicode')
matrix = vec.fit_transform([word for word,_ in pairs])
model = LogisticRegression(C=8,random_state=42).fit(matrix,[family for _,family in pairs])
FAMILIES = [*model.classes_,'Autre']

def predict(text):
    x = vec.transform([text])
    probs = model.predict_proba(x)[0]
    order = probs.argsort()
    label = str(model.classes_[order[-1]])
    similarities = (matrix @ x.T).toarray().ravel()
    best = max((i for i,(_,f) in enumerate(pairs) if f==label),key=lambda j: similarities[j])
    accepted = probs.max() >= .55 and probs.max()-probs[order[-2]] >= .18 and similarities[best]>=.31
    return dict(suggestion=label if accepted else '', score=round(float(probs.max())*100),
                example=pairs[best][0] if accepted else '')

def decode(text):
    rows, issues, seen = [], [], set()
    if len(text)>120000:
        raise ValueError('CSV trop volumineux.')
    raw=text.lstrip('\ufeff').strip()
    r=csv.reader(io.StringIO(raw),delimiter=';' if ';' in raw.partition('\n')[0] else ',',strict=True)
    if next(r,[])!=FIELDS:
        raise ValueError('Colonnes attendues dans cet ordre : '+' ; '.join(FIELDS))
    for line in r:
        if not line: continue
        if r.line_num>151: raise ValueError('Maximum 150 lignes.')
        try:
            if len(line)!=9: raise ValueError('9 colonnes obligatoires')
            t,c,d,q,w,f,k,p,m=[v.strip() for v in line]
            for field in (t,c,d):
                if not field or len(field)>100 or not field[0].isalnum() or not field.isprintable():
                    raise ValueError('repère ou désignation absent ou invalide')
            key=(t.casefold(),c.casefold())
            if key in seen: raise ValueError('départ en double')
            if p not in PHASES+['3P'] or m not in ('oui','non') or (p=='3P' and m=='oui'):
                raise ValueError('phase L1/L2/L3 ou 3P fixe attendue, mobile oui/non')
            values=[]
            for name,s,limit in zip(FIELDS[3:7],(q,w,f,k),(100000,1e8,1,1)):
                s=s.replace(',','.')
                if not re.fullmatch(r'\d+(?:\.\d+)?',s) or not 0<float(s)<=limit:
                    raise ValueError(f'{name} obligatoire dans ]0, {limit}]')
                values.append(float(s))
            q,w,f,k=values
            if not q.is_integer() or f<.01: raise ValueError('quantité entière et FP ≥ 0,01 requis pour cette étude')
            seen.add(key)
            rows.append(dict(tableau=t,circuit=c,designation=d,quantite=int(q),puissance_W=w,fp=f,k=k,phase=p,mobile=m))
        except ValueError as e:
            issues.append(f'Ligne {r.line_num} · {e}')
    if issues: raise ValueError('\n'.join(issues))
    if not rows: raise ValueError('Aucun circuit.')
    if len({x['tableau'] for x in rows})>10: raise ValueError('10 tableaux maximum par étude.')
    return rows

def loads(rows,field):
    return [sum(r['amp'] for r in rows if r[field] in (p,'3P')) for p in PHASES]

def balance(rows):
    fixed=[r for r in rows if r['mobile']=='non']
    moving=[r for r in rows if r['mobile']=='oui']
    for r in rows: r['proposal']=r['phase']
    if not moving: return 'Tout verrouillé'
    base=loads(fixed,'phase')
    n=len(moving)
    A=np.zeros((n+3,3*n+1))
    for j,r in enumerate(moving):
        A[j,j*3:j*3+3]=1
        A[n:,j*3:j*3+3]=np.eye(3)*r['amp']
    A[n:,-1]=-1
    constraints=LinearConstraint(A,np.r_[np.ones(n),[-np.inf]*3],np.r_[np.ones(n),-np.array(base)])
    def solve(cost,cap):
        return milp(cost,integrality=np.r_[np.ones(3*n),0],
            bounds=Bounds(np.zeros(3*n+1),np.r_[np.ones(3*n),cap]),
            constraints=constraints,options={'time_limit':1.0,'mip_rel_gap':0.0})
    opt=solve(np.r_[np.zeros(n*3),1],max(loads(rows,'phase'))+1e-6)
    if not opt.success: return 'Optimum non prouvé · existant conservé'
    cost=[int(r['phase']!=p) for r in moving for p in PHASES]
    second=solve(cost+[0],opt.fun+1e-6)
    sol=second if second.success else opt
    for r,assignment in zip(moving,sol.x[:-1].reshape(-1,3)):
        r['proposal']=PHASES[int(assignment.argmax())]
    if max(loads(rows,'proposal'))>max(loads(rows,'phase'))+1e-5:
        raise ValueError('Solution incohérente, étude interrompue.')
    return 'Pic et déplacements minimisés' if second.success else 'Pic optimal · déplacements non garantis'

def analyse(text,voltage):
    if not 100<=voltage<=500: raise ValueError('Tension simple attendue entre 100 et 500 V.')
    rows=decode(text)
    groups={}
    for r in rows:
        r.update(predict(r['designation']))
        r['watts']=r['quantite']*r['puissance_W']*r['k']
        r['amp']=r['watts']/(voltage*r['fp']*(3 if r['phase']=='3P' else 1))
        groups.setdefault(r['tableau'],[]).append(r)
    panels=[]
    for t,rs in groups.items():
        status=balance(rs)
        panels.append(dict(name=t,status=status,before=loads(rs,'phase'),after=loads(rs,'proposal'),
            changes=sum(r['phase']!=r['proposal'] for r in rs),watts=sum(r['watts'] for r in rs)))
    return dict(rows=rows,panels=panels,families=FAMILIES,voltage=voltage)
