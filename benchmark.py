from engine import *
from sklearn.metrics import f1_score

def bench():
    rows=[]
    with (ROOT/'data/validation.csv').open(encoding='utf8') as f:
        for label, words in csv.reader(f,delimiter=';'):
            for text in words.split('|'):
                r=predict(text)
                rows.append((text,label,r['suggestion'] or 'Abstention',r['score']))
    scope=[r for r in rows if r[1]!='Hors domaine']
    other=[r for r in rows if r[1]=='Hors domaine']
    proposed=[r for r in scope if r[2]!='Abstention']
    correct=sum(r[1]==r[2] for r in proposed)
    f1=f1_score([r[1] for r in scope],[r[2] for r in scope],labels=FAMILIES[:-1],average='macro',zero_division=0)
    md=f"""# Expérience reproductible · données synthétiques uniquement

Corpus distinct de celui de l’entraînement, construit pour ce prototype. Aucun essai sur un dossier professionnel. Des expressions proches existent dans les deux corpus. Cette expérience n’est pas une estimation de généralisation réelle.

- Couverture dans le périmètre · {len(proposed)}/{len(scope)}
- Suggestions correctes parmi les propositions dans le périmètre · {correct}/{len(proposed)}
- Macro-F1 sur les cinq familles, refus inclus dans les faux négatifs · {f1:.3f}
- Refus hors périmètre · {sum(r[2]=='Abstention' for r in other)}/{len(other)}

Un score élevé peut accompagner une erreur. Le contrôle humain est obligatoire avant toute exploitation.

## Comparaison électrique

|Tableau|Avant A|Glouton A|Solveur A|Changements|
|---|---:|---:|---:|---:|
"""
    result=analyse((ROOT/'data/demo.csv').read_text(),230)
    for p in result['panels']:
        rs=[r for r in result['rows'] if r['tableau']==p['name']]
        greedy=loads([r for r in rs if r['mobile']=='non'],'phase')
        for r in sorted((r for r in rs if r['mobile']=='oui'),key=lambda r:-r['amp']):
            greedy[greedy.index(min(greedy))]+=r['amp']
        md+=f"|{p['name']}|{max(p['before']):.3f}|{max(greedy):.3f}|{max(p['after']):.3f}|{p['changes']}|\n"
    md+="\nLe glouton place chaque départ mobile par courant décroissant sur la phase la moins chargée. Un pic plus faible ne démontre aucune économie de kWh. Le test test_exact énumère les affectations sur ces deux tableaux.\n\n## Prédictions\n\n|Texte|Attendu|IA|Score indicatif|\n|---|---|---|---|\n"
    for r in rows: md+='|'+'|'.join(map(str,r))+'|\n'
    (ROOT/'RESULTATS.md').write_text(md,encoding='utf8')

if __name__=='__main__': bench()
