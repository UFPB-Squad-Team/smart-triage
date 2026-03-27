import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import time

# Importações da nossa arquitetura limpa (camada de domínio/inferência)
from smart_triage.classifier import SmartClassifierProduction
from smart_triage.nlp_engine import analyzer

# ==========================================
# 1. CONFIGURAÇÃO DA PÁGINA E ESTILOS (UI/UX)
# ==========================================
st.set_page_config(page_title="Smart Triage AI", page_icon="⚡", layout="wide")

# Injeção de CSS Customizado para visual de SaaS (Esconde marcas d'água e estiliza cards)
st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    div[data-testid="metric-container"] {
        background-color: #f8f9fa;
        border: 1px solid #e0e0e0;
        padding: 5% 10% 5% 10%;
        border-radius: 10px;
        box-shadow: 2px 2px 10px rgba(0, 0, 0, 0.05);
    }
    </style>
""", unsafe_allow_html=True)


# ==========================================
# 2. CARREGAMENTO DOS MODELOS (INFERÊNCIA)
# ==========================================
# Descoberta de caminhos dinâmicos (Resiliência de SO)
BASE_DIR = Path(__file__).resolve().parent.parent.parent

@st.cache_resource
def load_classifier():
    model_path = BASE_DIR / 'models' / 'sentiment' / 'clf_improved_model.joblib'
    encoder_path = BASE_DIR / 'models' / 'sentiment' / 'clf_improved_label_encoder.joblib'
    return SmartClassifierProduction(model_path=str(model_path), encoder_path=str(encoder_path))

clf = load_classifier()


# ==========================================
# 3. COMPONENTES VISUAIS (FUNÇÕES AUXILIARES)
# ==========================================
def render_kpis(df_result):
    """Calcula e renderiza os KPIs de Negócio."""
    total_tickets = len(df_result)
    criticos = len(df_result[df_result["Sentimento"] == "CRÍTICO"])
    taxa_criticos = (criticos / total_tickets) * 100 if total_tickets > 0 else 0
    
    # Matemática de ROI: Tempo salvo (assumindo 3 min por triagem manual humana)
    horas_poupadas = (total_tickets * 3) / 60
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(label="📥 Total de Tickets", value=total_tickets)
    with col2:
        st.metric(label="🚨 Tickets CRÍTICOS", value=criticos, delta=f"{taxa_criticos:.1f}% da base", delta_color="inverse")
    with col3:
        st.metric(label="⏱️ Horas Salvas (IA)", value=f"{horas_poupadas:.1f}h", delta="Eficiência Operacional")
    with col4:
        st.metric(label="🧠 Acurácia Estimada", value="86%", delta="F1-Score (Validação)")

def render_charts(df_result):
    """Renderiza gráficos de alta fidelidade usando Plotly."""
    col1, col2 = st.columns([1.5, 1]) 
    cores_sentimento = {"CRÍTICO": "#e74c3c", "NEUTRO": "#f1c40f", "POSITIVO": "#2ecc71"}
    
    with col1:
        st.markdown("<h4 style='text-align: center;'>Gargalos por Departamento</h4>", unsafe_allow_html=True)
        df_grouped = df_result.groupby(['Departamento', 'Sentimento']).size().reset_index(name='Volume')
        fig_bar = px.bar(df_grouped, x='Departamento', y='Volume', color='Sentimento', 
                         barmode='group', color_discrete_map=cores_sentimento, text_auto=True)
        fig_bar.update_layout(plot_bgcolor="rgba(0,0,0,0)", margin=dict(t=20, l=0, r=0, b=0))
        st.plotly_chart(fig_bar, use_container_width=True)
        
    with col2:
        st.markdown("<h4 style='text-align: center;'>Distribuição de Risco (Geral)</h4>", unsafe_allow_html=True)
        fig_pie = px.pie(df_result, names='Sentimento', hole=0.5, 
                         color='Sentimento', color_discrete_map=cores_sentimento)
        fig_pie.update_layout(margin=dict(t=20, l=0, r=0, b=0), showlegend=False)
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)


# ==========================================
# 4. APLICAÇÃO PRINCIPAL (MAIN)
# ==========================================
st.title("⚡ Smart Triage - Painel de Inteligência CX")
st.markdown("Plataforma de **Machine Learning** para roteamento autônomo e análise de sentimento em escala.")

# --- BARRA LATERAL (SIDEBAR) ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2083/2083213.png", width=80) 
    st.header("1. Ingestão de Dados")
    uploaded_file = st.file_uploader("Upload do lote (CSV)", type=["csv"])
    
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        text_column = st.selectbox("Selecione a coluna de texto:", df.columns.tolist())
        iniciar = st.button("🚀 Processar com IA", type="primary", use_container_width=True)

# --- LÓGICA DE PROCESSAMENTO EM LOTE ---
if uploaded_file is not None and 'iniciar' in locals() and iniciar:
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    sentimentos, departamentos = [], []
    total_rows = len(df)
    start_time = time.time()
    
    for i, row in df.iterrows():
        texto = str(row[text_column])
        sent, depto, _ = clf.predict(texto.lower())
        sentimentos.append(sent)
        departamentos.append(depto)
        
        # Animação de progresso suave
        progress_bar.progress((i + 1) / total_rows)
        status_text.markdown(f"**Analisando tensores e roteando:** `{i+1} de {total_rows}`...")
        
    status_text.empty()
    progress_bar.empty()
    
    # Salva os resultados no DataFrame e no Estado da Sessão
    df["Sentimento"] = sentimentos
    df["Departamento"] = departamentos
    st.session_state['df_result'] = df
    st.session_state['text_column'] = text_column # Guarda a coluna de texto original
    st.success(f"✅ Lote processado com sucesso em {time.time() - start_time:.2f} segundos!")


# --- RENDERIZAÇÃO DO DASHBOARD (PÓS-PROCESSAMENTO) ---
if 'df_result' in st.session_state:
    df_result = st.session_state['df_result']
    txt_col = st.session_state['text_column']
    
    # Renderiza os filtros na Sidebar garantindo que a variável existe
    with st.sidebar:
        st.divider()
        st.header("2. Filtros Dinâmicos")
        opcoes_depto = df_result["Departamento"].unique()
        filtro_depto = st.multiselect("Filtrar Departamento", options=opcoes_depto, default=opcoes_depto)
        
        opcoes_sentimento = df_result["Sentimento"].unique()
        filtro_sentimento = st.multiselect("Filtrar Risco", options=opcoes_sentimento, default=opcoes_sentimento)
    
    # Aplica os filtros matemáticos da Sidebar
    df_filtrado = df_result[(df_result["Departamento"].isin(filtro_depto)) & (df_result["Sentimento"].isin(filtro_sentimento))]
    
    st.divider()
    
    # Divisão da interface em ABAS (TABS)
    tab1, tab2 = st.tabs(["📊 Visão Gerencial (BI)", "📋 Fila de Operação (Triagem)"])
    
    with tab1:
        st.markdown("### Painel Executivo")
        render_kpis(df_filtrado)
        st.write("") 
        render_charts(df_filtrado)
        
    with tab2:
        st.markdown("### Fila de Trabalho Roteada")
        
        # Mágica da Priorização: Forçando os Críticos para o topo
        ordem_prioridade = {"CRÍTICO": 1, "NEUTRO": 2, "POSITIVO": 3}
        df_filtrado["_peso"] = df_filtrado["Sentimento"].map(ordem_prioridade)
        df_display = df_filtrado.sort_values(by="_peso").drop(columns=["_peso"])
        
        # Seleção e renomeação de colunas
        df_display = df_display[[txt_col, "Departamento", "Sentimento"]].copy()
        df_display.rename(columns={
            txt_col: "Comentário do Cliente",
            "Departamento": "Departamento Destino",
            "Sentimento": "Urgência / Risco"
        }, inplace=True)
        
        # Tabela profissional interativa
        st.dataframe(
            df_display,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Comentário do Cliente": st.column_config.TextColumn("💬 Comentário do Cliente", width="large"),
                "Departamento Destino": st.column_config.TextColumn("🏢 Departamento", width="medium"),
                "Urgência / Risco": st.column_config.TextColumn("🚨 Risco", width="small")
            }
        )
        st.caption("💡 Dica: Clique no cabeçalho de qualquer coluna para alterar a ordenação.")
        
        # Botão de Exportação
        csv = df_display.to_csv(index=False).encode('utf-8')
        st.download_button(label="📥 Exportar Fila (CSV)", data=csv, file_name='triage_export.csv', mime='text/csv')

else:
    if uploaded_file is None:
        st.info("👈 Faça o upload da base de clientes na barra lateral (formato CSV) para iniciar a inteligência artificial.")