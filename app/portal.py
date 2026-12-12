import os,requests,streamlit as st,pandas as pd
from sqlalchemy import create_engine
st.set_page_config(page_title='AzileHub Industrial AI',layout='wide')
st.title('AzileHub Industrial AI — Simulation')
if not st.user.is_logged_in:
    st.button('Sign in',on_click=st.login); st.stop()
if st.button('Sign out'): st.logout()
roles=st.user.get('roles',[])
if not set(roles)&{'operator','engineer','admin'}: st.error('No authorized role'); st.stop()
try: d=pd.read_sql('SELECT * FROM sensor_demo',create_engine(os.environ['DATABASE_URL']))
except Exception: st.warning('Run trainer first'); st.stop()
page=st.sidebar.radio('Module',['Plant efficiency','Asset health','Predictive maintenance','AI assistant','Model registry','AIOps'])
if page=='Plant efficiency':
    st.metric('Mean OEE',f'{d.oee.mean():.1%}'); st.line_chart(d[['oee','plant-efficiency_prediction']].head(100)); st.line_chart(d[['energy','energy_prediction']].head(100))
elif page=='Asset health': st.dataframe(d[['asset_id','temperature','vibration','asset-health_prediction','fault_prediction']])
elif page=='Predictive maintenance': st.dataframe(d[['asset_id','rul','maintenance_prediction']])
elif page=='Model registry':
    if not set(roles)&{'engineer','admin'}: st.error('Engineer role required'); st.stop()
    import mlflow
    st.write([m.name for m in mlflow.MlflowClient().search_registered_models()])
elif page=='AIOps': st.write('Grafana is available on server localhost:3000 via SSH tunnel.'); st.json(requests.get('http://api:8000/health',timeout=5).json())
else:
    q=st.chat_input('Ask about synthetic plant data')
    if q:
        try:
            result=requests.post('http://litellm:4000/v1/chat/completions',headers={'Authorization':'Bearer '+os.environ['LITELLM_MASTER_KEY']},json={'model':'industrial-chat','messages':[{'role':'system','content':f'Simulation only. No operational instructions. Mean OEE {d.oee.mean():.3f}'},{'role':'user','content':q}]},timeout=120); result.raise_for_status(); st.write(result.json()['choices'][0]['message']['content'])
        except Exception: st.error('GPU gateway unavailable')
