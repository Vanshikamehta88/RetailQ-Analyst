import sqlite3
from pathlib import Path
import numpy as np
from analysis import ROOT, load_data, analyze, run

def test_metrics():
    r=analyze(load_data(ROOT/'data/demo.csv')); m=r['metrics']
    assert np.isclose(m['Gross sales']-m['Returns'],m['Net sales'])
    assert 0<=m['Repeat customer rate']<=1
    assert r['segments'].customers.sum()==m['Known customers']
    assert r['audit']['raw_rows']==r['audit']['valid_rows']+r['audit']['excluded_rows']

def test_retention():
    r=analyze(load_data(ROOT/'data/demo.csv')); c=r['cohorts']
    assert (c[0]==1).all()
    v=c.to_numpy(); assert ((v[~np.isnan(v)]>=0)&(v[~np.isnan(v)]<=1)).all()
    assert c.iloc[-1,1:].isna().all()

def test_forecast():
    r=analyze(load_data(ROOT/'data/demo.csv')); h=r['history']; f=r['future']
    assert h.test_prediction.notna().sum()==4
    assert f.index.min()>h.index.max()
    assert len(f)==4 and (r['scores'].MAE>=0).all()
    assert np.isclose(r['scores'].iloc[0].MAE, np.abs(h.actual-h.test_prediction).mean())

def test_sql_and_export(tmp_path):
    r=run(ROOT/'data/demo.csv',tmp_path,'SYNTHETIC PRACTICE DATA')
    with sqlite3.connect(tmp_path/'retail.db') as db:
        for q in (ROOT/'business_questions.sql').read_text().split(';'):
            if q.strip(): assert db.execute(q).fetchall()
        assert np.isclose(db.execute('SELECT SUM(amount) FROM transactions').fetchone()[0],r['metrics']['Net sales'])
    assert 'SYNTHETIC PRACTICE DATA' in (tmp_path/'dashboard.html').read_text()
