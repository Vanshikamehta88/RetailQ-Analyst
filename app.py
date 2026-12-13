"""Optional interactive dashboard. Run: streamlit run app.py"""
from pathlib import Path
import streamlit as st
from analysis import ROOT, analyze, load_data, figures

st.set_page_config(page_title='RetailIQ',layout='wide')
st.title('RetailIQ | Analyst Edition')
file = st.sidebar.selectbox('Dataset', ['Practice data'] + [p.name for p in (ROOT/'data').glob('*.xlsx')])
path=ROOT/'data'/('demo.csv' if file=='Practice data' else file)
@st.cache_data
def results(path, modified):
    return analyze(load_data(path))
r=results(str(path),path.stat().st_mtime)
if file=='Practice data': st.warning('Synthetic practice data — not actual retailer results.')
else: st.caption('User-supplied workbook: verify the source before publishing.')
cols=st.columns(4)
for col,key in zip(cols,['Net sales','Orders','Known customers','Average order value']):
    v=r['metrics'][key]; col.metric(key,f'£{v:,.2f}' if key in ['Net sales','Average order value'] else f'{v:,}')
for fig in figures(r): st.plotly_chart(fig,use_container_width=True)
st.subheader('Forecast evaluation'); st.dataframe(r['scores'])
st.subheader('Market comparison'); st.write(r['statistics']); st.caption('Mann–Whitney tests distributions, not causation or a difference in means.')
st.subheader('Data quality'); st.write(r['audit'])
st.subheader('What-if: inactive customer campaign')
n=int(r['rfm'].segment.eq('High-value inactive').sum()); st.write(f'{n} high-value inactive customers in this dataset.')
rate=st.slider('Assumed response rate (%)',0,30,5)/100
value=st.number_input('Assumed order value (£)',min_value=0.,value=50.)
st.metric('Hypothetical gross sales',f'£{n*rate*value:,.2f}'); st.caption('One order per responder assumed. Not incremental revenue or profit.')
