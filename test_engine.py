import unittest,io,itertools
from openpyxl import load_workbook
from fastapi.testclient import TestClient
from app import app
from engine import *
demo=(ROOT/'data/demo.csv').read_text()
class Tests(unittest.TestCase):
    def test_power(self):
        data=demo.splitlines()[0]+'\nT;Q;PC;2;2300;1;0,5;L1;non\nT;Z;CTA;1;6900;1;1;3P;non'
        self.assertEqual(analyse(data,230)['panels'][0]['after'],[20,10,10])
    def test_bad(self):
        for text in [demo.replace(';36;',';;'),demo.replace('0.95','NaN'),demo.replace('3P;non','3P;oui'),demo.replace('Q02','Q01'),demo.replace('0.95','0'),demo.replace('Dalles','=1+')]:
            with self.assertRaises(ValueError):analyse(text,230)
    def test_unknown(self):
        self.assertEqual(predict('X41')['suggestion'],'')
    def test_exact(self):
        a=analyse(demo,230)
        for p in a['panels']:
            rs=[r for r in a['rows'] if r['tableau']==p['name']]
            for r in rs:
                if r['mobile']=='non':self.assertEqual(r['phase'],r['proposal'])
            def outcomes():
                movable=[r for r in rs if r['mobile']=='oui']
                for order in itertools.product(PHASES,repeat=len(movable)):
                    for r in rs:r['alt']=r['phase']
                    for r,phase in zip(movable,order):r['alt']=phase
                    yield round(max(loads(rs,'alt')),6),sum(r['alt']!=r['phase'] for r in rs)
            self.assertEqual(min(outcomes()),(round(max(p['after']),6),p['changes']))
    def test_api(self):
        c=TestClient(app)
        data={'text':demo}
        rows=c.post('/analyse',json=data).json()['rows']
        data.update(decisions=['']*len(rows),approved=True,proposals=[r['proposal'] for r in rows])
        self.assertEqual(c.post('/export',json=data).status_code,422)
        data['approved']=False
        file=c.post('/export',json=data)
        wb=load_workbook(io.BytesIO(file.content))
        self.assertEqual(wb['Départs'].max_row,14)
        self.assertEqual(wb['Hypothèses']['B1'].value,'Brouillon')
        data.update(decisions=['Autre']*len(rows),approved=True)
        self.assertEqual(c.post('/export',json=data).status_code,200)
        data['proposals']=[]
        self.assertEqual(c.post('/export',json=data).status_code,409)
