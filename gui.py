import streamlit as st
import pandas as pd
import requests
import altair as alt

st.set_page_config(page_title='Monitorização da Rede Elétrica', page_icon='⚡', layout='wide')
st.title('Monitorização da Rede Elétrica')
URL = st.sidebar.text_input('Endereço do servidor', 'http://127.0.0.1:8000').rstrip('/')

# Consulta os dados sem modificar a base de dados.
def consultar(rota):
    resposta = requests.get(URL + rota, timeout=3)
    resposta.raise_for_status()
    return resposta.json()

intervalo = st.sidebar.selectbox('Intervalo do gráfico', ['Último minuto', 'Últimos 5 minutos', 'Última hora', 'Últimas 100 medições'])

nomes = {'normal': 'Normal', 'sobretensao': 'Sobretensão', 'subtensao': 'Subtensão', 'interrupcao': 'Interrupção'}

@st.fragment(run_every='2s')
def painel():
    try:
        consultar('/')
        medicoes = pd.DataFrame(consultar('/medicoes'))
        eventos = pd.DataFrame(consultar('/eventos'))
    except (requests.RequestException, ValueError) as erro:
        st.error(f'Não foi possível consultar o servidor: {erro}')
        return
    st.success('Servidor operacional')
    if medicoes.empty:
        st.info('Ainda não existem medições.')
    else:
        # Converte as datas UTC para a hora de Portugal continental.
        medicoes['data_hora'] = pd.to_datetime(medicoes['data_hora'], utc=True, format='mixed').dt.tz_convert('Europe/Lisbon')
        medicoes = medicoes.sort_values('id')
        ultima = medicoes.iloc[-1]
        idade = (pd.Timestamp.now(tz='UTC') - ultima['data_hora']).total_seconds()
        if idade > 15:
            st.warning('Sem novas medições há mais de 15 segundos. Os valores apresentados são históricos.')
        a,b,c,d = st.columns(4)
        a.metric('Última tensão', f"{ultima['tensao']:.2f} V")
        b.metric('Último estado', nomes.get(ultima['label'], ultima['label']))
        c.metric('Máxima (últimas 100)', f"{medicoes['tensao'].max():.2f} V")
        d.metric('Mínima (últimas 100)', f"{medicoes['tensao'].min():.2f} V")
        st.caption('Última medição: ' + ultima['data_hora'].strftime('%d/%m/%Y %H:%M:%S'))
        st.subheader('Histórico de tensão')
        # Filtra apenas o gráfico, sem apagar medições da base de dados.
        segundos = {'Último minuto': 60, 'Últimos 5 minutos': 300, 'Última hora': 3600}
        dados_grafico = medicoes.copy()
        if intervalo in segundos:
            inicio = pd.Timestamp.now(tz='UTC') - pd.Timedelta(seconds=segundos[intervalo])
            dados_grafico = dados_grafico[dados_grafico['data_hora'] >= inicio].copy()
        if dados_grafico.empty:
            st.info('Não existem medições no intervalo selecionado.')
        else:
            # Mantém a hora de Portugal continental na apresentação do gráfico.
            dados_grafico['hora_local'] = dados_grafico['data_hora'].dt.tz_localize(None)
            # Não liga pontos separados por mais de 15 segundos.
            dados_grafico['segmento'] = dados_grafico['data_hora'].diff().dt.total_seconds().gt(15).cumsum()
            formato = '%d/%m %H:%M' if intervalo == 'Últimas 100 medições' else '%H:%M:%S'
            maximo = max(300, float(dados_grafico['tensao'].max()) * 1.05)
            linha = alt.Chart(dados_grafico).mark_line(point=True).encode(
                x=alt.X('hora_local:T', title='Data e hora', axis=alt.Axis(format=formato)),
                y=alt.Y('tensao:Q', title='Tensão (V)', scale=alt.Scale(domain=[0, maximo])),
                detail='segmento:N',
                tooltip=[alt.Tooltip('hora_local:T', title='Data e hora', format='%d/%m/%Y %H:%M:%S'), 'tensao:Q', 'label:N'])
            limites = pd.DataFrame({'tensao':[11.5,207,230,253], 'limite':['Interrupção','Inferior','Nominal','Superior']})
            regras = alt.Chart(limites).mark_rule(strokeDash=[5,4]).encode(y='tensao:Q', color='limite:N', tooltip=['limite:N','tensao:Q'])
            st.altair_chart((linha + regras).properties(height=350), use_container_width=True)
        st.caption('O servidor disponibiliza até 100 medições; o intervalo selecionado filtra apenas esses dados.')
    st.subheader('Eventos registados (últimos 100)')
    colunas = st.columns(3)
    for coluna, tipo in zip(colunas, ['sobretensao','subtensao','interrupcao']):
        coluna.metric(nomes[tipo], 0 if eventos.empty else int((eventos['tipo']==tipo).sum()))
    if eventos.empty:
        st.info('Ainda não existem eventos registados.')
    else:
        eventos['tipo'] = eventos['tipo'].map(nomes).fillna(eventos['tipo'])
        eventos['estado'] = eventos['fim'].isna().map({True:'Em curso',False:'Terminado'})
        for campo in ['inicio','fim']:
            eventos[campo] = pd.to_datetime(eventos[campo], utc=True, format='mixed').dt.tz_convert('Europe/Lisbon').dt.strftime('%d/%m/%Y %H:%M:%S')
        st.dataframe(eventos.rename(columns={'tipo':'Tipo','inicio':'Início','fim':'Fim','duracao':'Duração (s)','tensao_max':'Máxima (V)','tensao_min':'Mínima (V)','num_medicoes':'Medições','estado':'Estado'}), hide_index=True, use_container_width=True)

painel()