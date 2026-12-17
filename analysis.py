"""RetailIQ: plain Python functions, one function per business question."""
from pathlib import Path
import argparse
import json
import sqlite3
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from scipy.stats import mannwhitneyu

ROOT = Path(__file__).resolve().parent
DEFAULT_DATA = ROOT / 'data/online_retail_II.xlsx'
UCI_SOURCE = 'UCI Online Retail II | historical data, 2009-2011'

def load_data(path):
    path = Path(path)
    if path.suffix.lower() == '.xlsx':
        # The two UCI worksheets overlap in December 2010. Keep one copy of
        # matching rows across worksheets, preserving repeated lines within a sheet.
        sheets = list(pd.read_excel(path, sheet_name=None).values())
        source_rows = sum(len(sheet) for sheet in sheets)
        tagged = []
        for sheet in sheets:
            sheet = sheet.copy()
            sheet['_occurrence'] = sheet.groupby(list(sheet.columns), dropna=False, sort=False).cumcount()
            tagged.append(sheet)
        df = pd.concat(tagged, ignore_index=True).drop_duplicates().drop(columns='_occurrence').reset_index(drop=True)
        df.attrs['source_rows'] = source_rows
        df.attrs['cross_sheet_overlap_rows'] = source_rows - len(df)
    else:
        df = pd.read_csv(path)
    aliases = {'invoice':'invoice','invoiceno':'invoice','stockcode':'stock_code',
               'quantity':'quantity','date':'date','invoicedate':'date','price':'price','unitprice':'price',
               'customerid':'customer','country':'country'}
    return df.rename(columns=lambda c: aliases.get(''.join(x for x in str(c).lower() if x.isalnum()), c))

def clean_data(raw):
    cols = ['invoice','stock_code','quantity','date','price','customer','country']
    df = raw[cols].copy()
    for c in ['invoice','stock_code','customer','country']:
        df[c] = df[c].astype('string').str.strip().replace('',pd.NA)
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    for c in ['quantity','price']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    # Do not assume identical source lines are accidental duplicates: keep and report them.
    duplicate_rows = int(df.duplicated().sum())
    valid = (df.invoice.notna() & df.stock_code.str.fullmatch(r'\d{5}[A-Za-z]{0,3}',na=False)
             & df.date.notna() & np.isfinite(df.quantity) & np.isfinite(df.price)
             & (df.quantity != 0) & (df.price > 0)
             & ~(df.invoice.str.upper().str.startswith('C',na=False) & (df.quantity > 0)))
    df = df.loc[valid].copy()
    df['country'] = df.country.fillna('Unknown')
    df['amount'] = df.quantity * df.price
    df['month'] = df.date.dt.to_period('M').astype(str)
    source_rows = raw.attrs.get('source_rows', len(raw))
    audit = {'raw_rows':source_rows,'valid_rows':len(df),'excluded_rows':source_rows-len(df),
             'cross_sheet_overlap_rows':raw.attrs.get('cross_sheet_overlap_rows',0),
             'merchandise_filter_exclusions':len(raw)-len(df),
             'identical_rows_flagged':duplicate_rows,'missing_customer_rows':int(df.customer.isna().sum())}
    if not (df.amount > 0).any(): raise ValueError('No valid merchandise sales.')
    return df, audit

def business_metrics(df):
    sales = df[df.amount > 0]
    known = sales.dropna(subset=['customer'])
    orders = sales.invoice.nunique()
    frequency = known.groupby('customer').invoice.nunique()
    gross = float(sales.amount.sum())
    return {'Gross sales':gross,'Returns':float(-df.loc[df.amount<0,'amount'].sum()),
            'Net sales':float(df.amount.sum()),'Orders':int(orders),'Known customers':int(len(frequency)),
            'Average order value':gross/orders,'Repeat customer rate':float(frequency.gt(1).mean()) if len(frequency) else None,
            'Identified sales share':float(known.amount.sum()/gross)}

def customer_segments(df):
    sales = df[(df.amount>0)&df.customer.notna()]
    ref = df.date.max().normalize()+pd.Timedelta(days=1)
    rfm = sales.groupby('customer').agg(last_order=('date','max'),frequency=('invoice','nunique'),monetary=('amount','sum')).reset_index()
    rfm['recency'] = (ref-rfm.last_order.dt.normalize()).dt.days
    # Simple business rules, not a prediction of churn.
    high = rfm.monetary.quantile(.75)
    rfm['segment'] = np.select([(rfm.recency>90)&(rfm.monetary>=high),
                                (rfm.recency<=90)&(rfm.frequency>=3),
                                rfm.recency>90],
                               ['High-value inactive','Repeat active','Other inactive'], default='Recent / occasional')
    summary = rfm.groupby('segment').agg(customers=('customer','size'),gross_sales=('monetary','sum')).reset_index()
    return rfm,summary

def retention(df):
    sales = df[(df.amount>0)&df.customer.notna()][['customer','month']].drop_duplicates().copy()
    if sales.empty: return pd.DataFrame()
    sales['month'] = pd.PeriodIndex(sales.month,freq='M')
    sales['cohort'] = sales.groupby('customer').month.transform('min')
    first,last = df.date.min().to_period('M'),df.date.max().to_period('M')
    # Omit boundary months; first observed purchase is not necessarily first-ever purchase.
    sales = sales[(sales.cohort>first)&(sales.month<last)].copy()
    if sales.empty: return pd.DataFrame()
    sales['age'] = (sales.month.dt.year-sales.cohort.dt.year)*12 + sales.month.dt.month-sales.cohort.dt.month
    counts = sales.groupby(['cohort','age']).customer.nunique().unstack(fill_value=0)
    max_age = (last - min(counts.index)).n - 1
    counts = counts.reindex(columns=range(max_age+1),fill_value=0)
    matrix = counts.div(counts[0],axis=0)
    for c in matrix.index:
        for age in matrix.columns:
            if c+int(age)>=last: matrix.loc[c,age]=np.nan
    matrix.index=matrix.index.astype(str)
    return matrix

def compare_markets(df):
    # One average order value per customer, avoiding treating each line as independent.
    known=df[(df.amount>0)&df.customer.notna()]
    countries=known.groupby('customer').country.agg(['first','nunique'])
    avg=known.groupby(['customer','invoice']).amount.sum().groupby('customer').mean()
    eligible=countries[(countries['nunique']==1)&countries['first'].ne('Unknown')].join(avg.rename('aov'))
    uk=eligible.loc[eligible['first'].eq('United Kingdom'),'aov']; other=eligible.loc[eligible['first'].ne('United Kingdom'),'aov']
    if min(len(uk),len(other))<10: return {'status':'Not enough customers for a comparison'}
    test=mannwhitneyu(uk,other,alternative='two-sided')
    return {'status':'ok','UK customers':len(uk),'Other customers':len(other),'UK median AOV':float(uk.median()),
            'Other median AOV':float(other.median()),'p_value':float(test.pvalue)}

def forecast(df):
    # Drop possibly partial boundary weeks. Hold out 4 weeks before forecasting the future.
    weekly=df.set_index('date').amount.resample('W-SUN').sum().iloc[1:-1]
    if len(weekly)<12: return pd.DataFrame(),pd.DataFrame(),pd.DataFrame()
    train,hold=weekly.iloc[:-4],weekly.iloc[-4:]
    def predictions(values):
        return {'Last week':float(values.iloc[-1]),'4-week average':float(values.iloc[-4:].mean())}
    rows=[]
    for name,pred in predictions(train).items():
        rows.append({'model':name,'MAE':float(np.abs(hold-pred).mean()),'RMSE':float(np.sqrt(((hold-pred)**2).mean()))})
    scores=pd.DataFrame(rows).sort_values('MAE'); best=scores.iloc[0].model
    history=weekly.rename('actual').to_frame(); history['test_prediction']=np.nan
    history.loc[hold.index,'test_prediction']=predictions(train)[best]
    future=pd.DataFrame({'forecast':predictions(weekly)[best]},index=pd.date_range(weekly.index[-1]+pd.Timedelta(weeks=1),periods=4,freq='W-SUN'))
    return scores,history,future

def analyze(raw):
    df,audit=clean_data(raw); metrics=business_metrics(df); rfm,segments=customer_segments(df)
    monthly=df.groupby('month').amount.sum().reset_index(name='net_sales')
    markets=df[df.amount>0].groupby('country').amount.sum().nlargest(10).reset_index(name='gross_sales')
    scores,history,future=forecast(df)
    return dict(df=df,audit=audit,metrics=metrics,rfm=rfm,segments=segments,monthly=monthly,markets=markets,
                cohorts=retention(df),statistics=compare_markets(df),scores=scores,history=history,future=future)

def load_preview(folder=ROOT/'preview'):
    """Read published aggregate results without the original large workbook."""
    folder = Path(folder)
    r = json.loads((folder/'summary.json').read_text(encoding='utf-8'))
    for name in ['monthly','markets','segments','scores']:
        r[name] = pd.read_csv(folder/f'{name}.csv')
    r['cohorts'] = pd.read_csv(folder/'cohorts.csv', index_col=0)
    r['cohorts'].columns = r['cohorts'].columns.astype(int)
    for name in ['history','future']:
        r[name] = pd.read_csv(folder/f'{name}.csv', index_col=0, parse_dates=True)
    return r


def figures(r):
    figs=[px.line(r['monthly'],x='month',y='net_sales',markers=True,title='Monthly net merchandise sales (boundary months may be partial)'),
          px.bar(r['markets'],x='country',y='gross_sales',title='Top markets by gross sales'),
          px.bar(r['segments'],x='segment',y='customers',color='segment',title='Customer segments')]
    if not r['cohorts'].empty:
        m=r['cohorts']; figs.append(go.Figure(go.Heatmap(z=m.values,x=list(m.columns),y=list(m.index),colorscale='Blues',zmin=0,zmax=1,colorbar=dict(tickformat='.0%'))).update_layout(title='Monthly cohort retention',xaxis_title='Months since first observed purchase'))
    if not r['history'].empty:
        h,f=r['history'],r['future']; fig=go.Figure()
        for c in h: fig.add_scatter(x=h.index,y=h[c],name=c,mode='lines')
        fig.add_scatter(x=f.index,y=f.forecast,name='Next four weeks',mode='lines+markers',line=dict(dash='dash'))
        figs.append(fig.update_layout(title='Weekly net sales: baseline forecast and holdout'))
    for fig in figs: fig.update_layout(template='plotly_white',height=390,margin=dict(l=45,r=25,t=65,b=45))
    return figs

def run(path,out,source):
    import html
    r=analyze(load_data(path)); out=Path(out); out.mkdir(parents=True,exist_ok=True)
    for name in ['monthly','markets','segments','cohorts','scores','history','future']:
        r[name].to_csv(out/f'{name}.csv',index=name in ['cohorts','history','future'])
    (out/'summary.json').write_text(json.dumps({'source':source,'audit':r['audit'],'metrics':r['metrics'],'statistics':r['statistics']}, indent=2, default=lambda x:x.item()),encoding='utf-8')
    with sqlite3.connect(out/'retail.db') as db:
        r['df'].to_sql('transactions',db,index=False,if_exists='replace')
        r['segments'].to_sql('segments',db,index=False,if_exists='replace')
    def format_metric(k,v):
        if v is None: return 'N/A'
        if 'rate' in k or 'share' in k: return f'{v:.1%}'
        if k in ['Orders','Known customers']: return f'{v:,}'
        return f'£{v:,.2f}'
    metrics=''.join(f'<div class="k"><small>{html.escape(k)}</small><strong>{format_metric(k,v)}</strong></div>' for k,v in r['metrics'].items())
    charts=''.join(fig.to_html(full_html=False,include_plotlyjs=True if i==0 else False) for i,fig in enumerate(figures(r)))
    text=f'''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>RetailIQ</title><style>body{{font:16px Arial,sans-serif;background:#f1f5f9;color:#142238;margin:0}}main{{max-width:1120px;margin:auto;padding:28px}}.hero{{background:#16324f;color:white;padding:24px;border-radius:12px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin:20px 0}}.k,section{{background:white;border-radius:10px;padding:18px;margin-bottom:12px}}strong{{display:block;font-size:25px;margin-top:8px}}small{{color:#526277}}pre{{white-space:pre-wrap}}table{{border-collapse:collapse}}td,th{{padding:8px;border-bottom:1px solid #ddd}}</style></head><body><main><div class="hero"><h1>RetailIQ</h1><p>Customer retention, sales and forecasting</p><b>{html.escape(source)}</b></div><div class="grid">{metrics}</div>{charts}<section><h2>Forecast comparison</h2>{r['scores'].to_html(index=False, float_format=lambda x:f'{x:,.2f}')}</section><section><h2>Statistical comparison</h2><pre>{html.escape(str(r['statistics']))}</pre><p>Association only; a small p-value is not evidence of causality or business importance.</p><h2>Data quality</h2><pre>{html.escape(str(r['audit']))}</pre><p>Gross sales exclude returns; net sales include signed returns. Customer metrics exclude missing IDs. Forecast is a simple baseline, not a guarantee.</p></section></main></body></html>'''
    (out/'dashboard.html').write_text(text,encoding='utf-8')
    report=[f'# RetailIQ results — {source}','', '## Business metrics']+[f'- {k}: {format_metric(k,v)}' for k,v in r['metrics'].items()]+['','## Data quality',str(r['audit']),'','## Market comparison',str(r['statistics']),'','## Forecast comparison',r['scores'].to_string(index=False),'','## Decisions to investigate','- Inspect high-value inactive customers before designing a retention pilot.','- Investigate market differences in order size and product mix; do not infer causality.','- Compare forecast error with operational tolerance before planning inventory.','- Historical analysis does not establish current business performance or causal impact.']
    (out/'findings.md').write_text('\n'.join(report),encoding='utf-8')
    return r

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--data',type=Path,default=DEFAULT_DATA); p.add_argument('--out',type=Path,default=ROOT/'outputs/real'); p.add_argument('--source-label',default=None); a=p.parse_args()
    label = a.source_label or (UCI_SOURCE if a.data.resolve() == DEFAULT_DATA.resolve() else 'USER-SUPPLIED DATA — verify provenance')
    r=run(a.data,a.out,label); print(r['audit']); print('Dashboard:',a.out/'dashboard.html')
