import streamlit as st
import pandas as pd
import plotly.express as px

# configuração da pagina
st.set_page_config(
    page_title="Dashboard de Salarios na Area de Dados",
    page_icon=":bar_chart:",
    layout="wide",
)

# --- Carregamento dos dados ---
df = pd.read_csv("https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/refs/heads/main/dados-imersao-final.csv")

# Barra lateral de filtros
st.sidebar.header("Filtros")

# Filtro por ano
ano_opcoes = sorted(df['ano'].unique())
ano_selecionado = st.sidebar.multiselect("Ano", ano_opcoes, default=ano_opcoes)

# Por senioridade
senioridade_opcoes = sorted(df['senioridade'].unique())
senioridade_selecionada = st.sidebar.multiselect("Senioridade", senioridade_opcoes, default=senioridade_opcoes)

# Por tipo de contrato
contrato_opcoes = sorted(df['contrato'].unique())
contrato_selecionado = st.sidebar.multiselect("Tipo de Contrato", contrato_opcoes, default=contrato_opcoes)

# Por tamanho da empresa
tamanho_empresa_opcoes = sorted(df['tamanho_empresa'].unique())
tamanho_empresa_selecionado = st.sidebar.multiselect("Tamanho da Empresa", tamanho_empresa_opcoes, default=tamanho_empresa_opcoes)

df_filtrado = df[
    (df['ano'].isin(ano_selecionado)) &
    (df['senioridade'].isin(senioridade_selecionada)) &
    (df['contrato'].isin(contrato_selecionado)) &
    (df['tamanho_empresa'].isin(tamanho_empresa_selecionado))
]

# Main page
st.title("Dashboard de Salários na Área de Dados")
st.markdown("Análise de salários na área de dados com base em dados reais.")

# Metricas
st.subheader("Métricas Gerais (Salario em USD)")

if not df_filtrado.empty:
    salario_medio = df_filtrado['usd'].mean()
    salario_maximo = df_filtrado['usd'].max()
    total_registros = df_filtrado.shape[0]
    cargo_mais_frequente = df_filtrado['cargo'].mode()[0]
else:
    salario_medio = 0
    salario_maximo = 0
    total_registros = 0
    cargo_mais_frequente = "N/A"

col1, col2, col3, col4 = st.columns(4)
col1.metric("Salário médio", f"${salario_medio:,.0f}")
col2.metric("Salário máximo", f"${salario_maximo:,.0f}")
col3.metric("Total de registros", f"{total_registros:,}")
col4.metric("Cargo mais frequente", cargo_mais_frequente)

st.markdown("---")

# Gráficos(Plotly)
st.subheader("Graficos")
col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    if not df_filtrado.empty:
        top_cargos = df_filtrado.groupby('cargo')['usd'].mean().nlargest(10).sort_values(ascending=True).reset_index()
        grafico_cargo= px.bar(
            top_cargos,
            x='usd',
            y='cargo',
            title='Top 10 Cargos com Maior Salário Médio',
            orientation='h',
            labels={'usd': 'Salário Médio (USD)', 'cargo': 'Cargo'},
        )
        grafico_cargo.update_layout(title={'x':0.5}, yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(grafico_cargo, use_container_width=True)
    else:
        st.write("Nenhum dado disponível para os filtros selecionados.")

with col_graf2:
    if not df_filtrado.empty:
        grafico_hist = px.histogram(
            df_filtrado,
            x='usd',
            nbins=30,
            title="Distribuição de salários anuais",
            labels={'usd': 'Faixa salarial (USD)', 'count': ''}
        )
        grafico_hist.update_layout(title_x=0.1)
        st.plotly_chart(grafico_hist, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de distribuição.")

col_graf3, col_graf4 = st.columns(2)

with col_graf3:
    if not df_filtrado.empty:
        remoto_contagem = df_filtrado['remoto'].value_counts().reset_index()
        remoto_contagem.columns = ['tipo_trabalho', 'quantidade']
        grafico_remoto = px.pie(
            remoto_contagem,
            names='tipo_trabalho',
            values='quantidade',
            title='Proporção dos tipos de trabalho',
            hole=0.5
        )
        grafico_remoto.update_traces(textinfo='percent+label')
        grafico_remoto.update_layout(title_x=0.1)
        st.plotly_chart(grafico_remoto, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico dos tipos de trabalho.")

with col_graf4:
    if not df_filtrado.empty:
        df_ds = df_filtrado[df_filtrado['cargo'] == 'Data Scientist']
        media_ds_pais = df_ds.groupby('residencia_iso3')['usd'].mean().reset_index()
        grafico_ds = px.choropleth(
            media_ds_pais,
            locations='residencia_iso3',
            locationmode='ISO-3',
            color='usd',
            title='Salário médio de Data Scientists por País',
            color_continuous_scale=px.colors.sequential.Plasma,
            labels={'usd': 'Salário Médio (USD)'})
        grafico_ds.update_layout(title_x=0.1)
        st.plotly_chart(grafico_ds, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de Data Scientists por país.")

# Tabela dos dados
st.subheader("Tabela de Dados")
st.dataframe(df_filtrado, use_container_width=True)