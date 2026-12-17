import sqlite3
from pathlib import Path
import numpy as np
from analysis import ROOT, load_data, analyze, run

def test_metrics():
    r=analyze(load_data(ROOT/'tests/fixtures/demo.csv')); m=r['metrics']
    assert np.isclose(m['Gross sales']-m['Returns'],m['Net sales'])
    assert 0<=m['Repeat customer rate']<=1
    assert r['segments'].customers.sum()==m['Known customers']
    assert r['audit']['raw_rows']==r['audit']['valid_rows']+r['audit']['excluded_rows']

def test_retention():
    r=analyze(load_data(ROOT/'tests/fixtures/demo.csv')); c=r['cohorts']
    assert (c[0]==1).all()
    v=c.to_numpy(); assert ((v[~np.isnan(v)]>=0)&(v[~np.isnan(v)]<=1)).all()
    assert c.iloc[-1,1:].isna().all()

def test_forecast():
    r=analyze(load_data(ROOT/'tests/fixtures/demo.csv')); h=r['history']; f=r['future']
    assert h.test_prediction.notna().sum()==4
    assert f.index.min()>h.index.max()
    assert len(f)==4 and (r['scores'].MAE>=0).all()
    assert np.isclose(r['scores'].iloc[0].MAE, np.abs(h.actual-h.test_prediction).mean())

def test_sql_and_export(tmp_path):
    r=run(ROOT/'tests/fixtures/demo.csv',tmp_path,'SYNTHETIC PRACTICE DATA')
    with sqlite3.connect(tmp_path/'retail.db') as db:
        for q in (ROOT/'business_questions.sql').read_text().split(';'):
            if q.strip(): assert db.execute(q).fetchall()
        assert np.isclose(db.execute('SELECT SUM(amount) FROM transactions').fetchone()[0],r['metrics']['Net sales'])
    assert 'SYNTHETIC PRACTICE DATA' in (tmp_path/'dashboard.html').read_text()


def test_overlapping_excel_sheets(tmp_path):
    """Repeated lines within one sheet stay; matching copies across sheets do not."""
    import pandas as pd
    source=pd.DataFrame({'Invoice':[1,1,2],'StockCode':[12345,12345,12345],
                         'Description':['Gift']*3,'Quantity':[1,1,2],
                         'InvoiceDate':pd.to_datetime(['2010-12-01']*3),
                         'Price':[10.,10.,10.],'Customer ID':[100,100,100],
                         'Country':['United Kingdom']*3})
    path=tmp_path/'overlap.xlsx'
    with pd.ExcelWriter(path,engine='openpyxl') as writer:
        source.to_excel(writer,sheet_name='Year 1',index=False)
        source.iloc[[0,2]].to_excel(writer,sheet_name='Year 2',index=False)
    loaded=load_data(path)
    assert len(loaded)==3
    from analysis import clean_data
    cleaned,audit=clean_data(loaded)
    assert audit['raw_rows']==5 and audit['cross_sheet_overlap_rows']==2
    assert audit['valid_rows']==3 and audit['excluded_rows']==2
    assert audit['identical_rows_flagged']==1
