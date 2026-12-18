import csv, hashlib, json, sqlite3, unittest, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'workflow'))
from review_engine import ReviewEngine
class TestPortfolio(unittest.TestCase):
    def setUp(self):
        self.e=ReviewEngine(ROOT/'data/RevenueForecasts.csv')
        self.key,self.original=tuple(self.e.db.execute("SELECT key,original FROM forecasts LIMIT 1").fetchone())
    def test_manifest(self):
        for f,digest in json.loads((ROOT/'data/manifest.json').read_text()).items():
            self.assertEqual(hashlib.sha256((ROOT/'data'/f).read_bytes()).hexdigest(),digest)
    def test_counts(self):
        d=json.loads((ROOT/'data/dashboard-data.json').read_text())
        self.assertEqual(len(d['backtest']),342);self.assertEqual(len(d['actuals']),418);self.assertEqual(len(d['review']),15)
        self.assertEqual(len({r['ForecastKey'] for r in d['backtest']}),342)
        self.assertEqual(sum(r['RecordType']!='Historical replay' for r in d['review']),3)
    def test_metric(self):
        d=json.loads((ROOT/'data/dashboard-data.json').read_text())
        r=[x for x in d['backtest'] if x['split']=='holdout' and x['model']=='Holt-Winters']
        self.assertAlmostEqual(sum(abs(x['forecast']-x['actual']) for x in r)/sum(x['actual'] for x in r),.014,places=3)
    def test_submit_retry(self):
        for _ in range(2): self.e.submit('R',self.key,1,'note','analyst')
        self.assertEqual(self.e.db.execute('SELECT count(*) FROM events').fetchone()[0],1)
        with self.assertRaises(ValueError): self.e.submit('R',self.key,2,'note','analyst')
    def test_approval(self):
        self.e.submit('R',self.key,1,'note','analyst')
        with self.assertRaises(ValueError): self.e.decide('R','Approved','Analyst','note')
        for _ in range(2): self.e.decide('R','Approved','reviewer','accepted')
        self.assertEqual(self.e.effective(self.key),(self.original,1))
        self.assertEqual(self.e.db.execute('SELECT count(*) FROM events').fetchone()[0],2)
    def test_rejection(self):
        self.e.submit('R',self.key,1,'note','analyst')
        self.e.decide('R','Rejected','reviewer','declined')
        self.assertEqual(self.e.effective(self.key),(self.original,self.original))
    def test_invalid(self):
        with self.assertRaises(ValueError): self.e.submit('R',self.key,-1,'note','analyst')
        with self.assertRaises(KeyError): self.e.submit('R','missing',1,'note','analyst')
    def test_immutability(self):
        with self.assertRaises(sqlite3.IntegrityError): self.e.db.execute('UPDATE forecasts SET original=0')
        self.e.submit('R',self.key,1,'note','analyst')
        with self.assertRaises(sqlite3.IntegrityError): self.e.db.execute('DELETE FROM events')
    def test_duplicate_approval(self):
        for x in ['R','S']: self.e.submit(x,self.key,1,'note','analyst')
        self.e.decide('R','Approved','reviewer','yes')
        with self.assertRaises(sqlite3.IntegrityError): self.e.decide('S','Approved','reviewer','yes')
if __name__=='__main__':unittest.main()
