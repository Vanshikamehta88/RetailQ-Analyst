"""Optional interactive dashboard. Run: streamlit run app.py"""
from pathlib import Path
import streamlit as st
from analysis import DEFAULT_DATA, UCI_SOURCE, analyze, load_data, load_preview, figures

st.set_page_config(page_title='RetailIQ',layout='wide')
st.title('RetailIQ')
file = st.sidebar.selectbox('Dataset', ['Verified historical results', 'Recalculate from source workbook'])
@st.cache_data
def results(path, modified):
    return analyze(load_data(path))
if file == 'Verified historical results':
    r = load_preview()
    st.caption(r['source'])
else:
    if not DEFAULT_DATA.exists():
        st.error('Source workbook is missing from the data folder.')
        st.stop()
    with st.spinner('Analyzing the original retail workbook...'):
        r = results(str(DEFAULT_DATA), DEFAULT_DATA.stat().st_mtime)
    st.caption(UCI_SOURCE)
cols=st.columns(4)
for col,key in zip(cols,['Net sales','Orders','Known customers','Average order value']):
    v=r['metrics'][key]; col.metric(key,f'£{v:,.2f}' if key in ['Net sales','Average order value'] else f'{v:,}')
for fig in figures(r): st.plotly_chart(fig,use_container_width=True)
st.subheader('Forecast evaluation'); st.dataframe(r['scores'])
st.subheader('Market comparison'); st.write(r['statistics']); st.caption('Mann–Whitney tests distributions, not causation or a difference in means.')
st.subheader('Data quality'); st.write(r['audit'])
st.subheader('What-if: inactive customer campaign')
n=int(r['segments'].loc[r['segments'].segment.eq('High-value inactive'),'customers'].sum()); st.write(f'{n} high-value inactive customers in this dataset.')
rate=st.slider('Assumed response rate (%)',0,30,5)/100
value=st.number_input('Assumed order value (£)',min_value=0.,value=50.)
st.metric('Hypothetical gross sales',f'£{n*rate*value:,.2f}'); st.caption('One order per responder assumed. Not incremental revenue or profit.')
