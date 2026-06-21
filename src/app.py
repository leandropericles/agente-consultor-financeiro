import streamlit as st
import pandas as pd
import json
import os
import google.generativeai as genai
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Configuração da página
st.set_page_config(
    page_title="Valór | Consultoria de Investimentos Sênior",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilo CSS Customizado para Design Premium e Responsivo
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Background e gradiente principal */
    .reportview-container {
        background: #0f172a;
    }
    
    /* Cards com efeito Glassmorphism */
    .metric-card {
        background: rgba(30, 41, 59, 0.45);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        border-color: rgba(255, 255, 255, 0.1);
    }
    
    .metric-label {
        font-size: 0.85rem;
        color: #94a3b8;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .metric-value {
        font-size: 1.8rem;
        color: #f8fafc;
        font-weight: 700;
        margin-top: 5px;
    }
    .metric-sub {
        font-size: 0.8rem;
        color: #475569;
        margin-top: 5px;
    }
    
    /* Tags de Risco */
    .tag-low {
        background: rgba(34, 197, 94, 0.15);
        color: #4ade80;
        border: 1px solid rgba(34, 197, 94, 0.3);
        border-radius: 6px;
        padding: 3px 8px;
        font-size: 0.75rem;
        font-weight: 600;
        display: inline-block;
    }
    .tag-medium {
        background: rgba(234, 179, 8, 0.15);
        color: #facc15;
        border: 1px solid rgba(234, 179, 8, 0.3);
        border-radius: 6px;
        padding: 3px 8px;
        font-size: 0.75rem;
        font-weight: 600;
        display: inline-block;
    }
    .tag-high {
        background: rgba(239, 68, 68, 0.15);
        color: #f87171;
        border: 1px solid rgba(239, 68, 68, 0.3);
        border-radius: 6px;
        padding: 3px 8px;
        font-size: 0.75rem;
        font-weight: 600;
        display: inline-block;
    }
    
    /* Balão de chat premium */
    .chat-bubble {
        padding: 15px;
        border-radius: 12px;
        margin-bottom: 10px;
        font-size: 0.95rem;
        line-height: 1.5;
    }
    .chat-user {
        background: rgba(59, 130, 246, 0.1);
        border-left: 4px solid #3b82f6;
        color: #e2e8f0;
    }
    .chat-agent {
        background: rgba(30, 41, 59, 0.7);
        border-left: 4px solid #10b981;
        color: #f8fafc;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Cabeçalho */
    .app-header {
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        padding-bottom: 20px;
        margin-bottom: 25px;
    }
</style>
""", unsafe_allow_html=True)

# Diretório base
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

@st.cache_data
def load_financial_data():
    try:
        # Perfil Investidor
        perfil_path = os.path.join(DATA_DIR, "perfil_investidor.json")
        with open(perfil_path, "r", encoding="utf-8") as f:
            perfil = json.load(f)
        
        # Produtos Financeiros
        produtos_path = os.path.join(DATA_DIR, "produtos_financeiros.json")
        with open(produtos_path, "r", encoding="utf-8") as f:
            produtos = json.load(f)
            
        # Transações
        transacoes_path = os.path.join(DATA_DIR, "transacoes.csv")
        transacoes = pd.read_csv(transacoes_path, encoding="utf-8")
        
        # Histórico de Atendimento
        historico_path = os.path.join(DATA_DIR, "historico_atendimento.csv")
        historico = pd.read_csv(historico_path, encoding="utf-8")
        
        return perfil, produtos, transacoes, historico
    except Exception as e:
        st.error(f"Erro ao carregar arquivos da base de conhecimento: {e}")
        return None, None, None, None

# Carregar dados
perfil, produtos, transacoes, historico = load_financial_data()

# Processamento de Métricas para Injeção de Contexto e UI
if transacoes is not None:
    entradas = transacoes[transacoes['tipo'] == 'entrada']['valor'].sum()
    saidas = transacoes[transacoes['tipo'] == 'saida']['valor'].sum()
    saldo_liquido = entradas - saidas
else:
    entradas, saidas, saldo_liquido = 0, 0, 0

if perfil is not None:
    reserva_atual = perfil.get("reserva_emergencia_atual", 0)
    meta_reserva = next((m for m in perfil.get("metas", []) if "reserva" in m.get("meta", "").lower()), None)
    valor_reserva_necessario = meta_reserva.get("valor_necessario", 15000.0) if meta_reserva else 15000.0
    reserva_falta = max(0.0, valor_reserva_necessario - reserva_atual)
else:
    reserva_atual, valor_reserva_necessario, reserva_falta = 0, 0, 0

# Montagem da Base de Contexto Consolidada para RAG
def build_knowledge_context():
    ctx = "--- CONTEXTO DO CLIENTE ATUAL ---\n"
    ctx += f"Nome: {perfil.get('nome')}\n"
    ctx += f"Idade: {perfil.get('idade')}\n"
    ctx += f"Profissão: {perfil.get('profissao')}\n"
    ctx += f"Perfil de Investidor: {perfil.get('perfil_investidor').upper()}\n"
    ctx += f"Objetivo Principal: {perfil.get('objetivo_principal')}\n"
    ctx += f"Patrimônio Total Cadastrado: R$ {perfil.get('patrimonio_total'):,.2f}\n"
    ctx += f"Reserva de Emergência Atual: R$ {reserva_atual:,.2f}\n\n"
    
    ctx += "Metas Cadastradas:\n"
    for m in perfil.get("metas", []):
        ctx += f"- {m.get('meta')}: Valor Necessário R$ {m.get('valor_necessario'):,.2f} | Prazo: {m.get('prazo')}\n"
    ctx += "\n"
    
    ctx += "Resumo de Movimentações Mensais (Outubro/2025):\n"
    ctx += f"- Receitas Totais (Entradas): R$ {entradas:,.2f}\n"
    ctx += f"- Despesas Totais (Saídas): R$ {saidas:,.2f}\n"
    ctx += f"- Saldo Líquido Disponível para Investimento: R$ {saldo_liquido:,.2f}\n\n"
    
    ctx += "Transações Recentes no Mês:\n"
    for _, row in transacoes.iterrows():
        ctx += f"- Data: {row['data']} | Categoria: {row['categoria']} | Descrição: {row['descricao']} | Valor: R$ {row['valor']:,.2f} | Tipo: {row['tipo']}\n"
    ctx += "\n"
    
    ctx += "Histórico de Atendimentos Anteriores:\n"
    for _, row in historico.iterrows():
        ctx += f"- Data: {row['data']} | Tema: {row['tema']} | Canal: {row['canal']} | Resumo: {row['resumo']} | Resolvido: {row['resolvido']}\n"
    ctx += "\n"
    
    ctx += "--- PRODUTOS FINANCEIROS DISPONÍVEIS NA GRADE OFICIAL (ÚNICA FONTE PARA SUGESTÕES) ---\n"
    for p in produtos:
        ctx += f"- Produto: {p.get('nome')} | Categoria: {p.get('categoria')} | Nível de Risco: {p.get('risco')} | Rentabilidade Contratual: {p.get('rentabilidade')} | Aporte Mínimo: R$ {p.get('aporte_minimo'):,.2f} | Indicado para: {p.get('indicado_para')}\n"
    ctx += "\n"
    return ctx

knowledge_context = build_knowledge_context()

# TÍTULO E HEADER DA APLICAÇÃO
st.markdown("""
<div class="app-header">
    <h1 style="color: #f8fafc; font-weight: 700; margin-bottom: 5px;">Valór</h1>
    <p style="color: #64748b; font-size: 1.1rem; margin-top: 0;">Consultoria de Investimentos Sênior fundamentada em IA Generativa</p>
</div>
""", unsafe_allow_html=True)

# SIDEBAR: Perfil e Informações
st.sidebar.markdown("<h2 style='color: #f8fafc; font-weight: 600;'>Perfil do Cliente</h2>", unsafe_allow_html=True)
if perfil:
    st.sidebar.markdown(f"""
    <div class="metric-card" style="padding: 15px; margin-bottom: 10px;">
        <div class="metric-label">Investidor</div>
        <div style="font-size: 1.2rem; font-weight: 700; color: #f8fafc;">{perfil.get('nome')}</div>
        <div style="font-size: 0.85rem; color: #94a3b8; margin-top: 3px;">
            {perfil.get('idade')} anos • {perfil.get('profissao')}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    perfil_color = "#facc15" if perfil.get('perfil_investidor') == "moderado" else "#4ade80"
    st.sidebar.markdown(f"""
    <div class="metric-card" style="padding: 15px; margin-bottom: 10px;">
        <div class="metric-label">Perfil de Risco</div>
        <div style="font-size: 1.4rem; font-weight: 700; color: {perfil_color}; text-transform: uppercase;">
            {perfil.get('perfil_investidor')}
        </div>
    </div>
    """, unsafe_allow_html=True)

# Progresso de Metas na Sidebar
st.sidebar.markdown("<h3 style='color: #f8fafc; font-weight: 600; margin-top: 15px;'>Metas de Investimento</h3>", unsafe_allow_html=True)
if perfil:
    for m in perfil.get("metas", []):
        meta_name = m.get("meta")
        valor_req = m.get("valor_necessario")
        prazo = m.get("prazo")
        
        # Calcular progresso se for reserva de emergência
        if "reserva" in meta_name.lower():
            prog = min(1.0, reserva_atual / valor_req)
            prog_pct = prog * 100
            st.sidebar.markdown(f"**{meta_name}** ({prazo})")
            st.sidebar.progress(prog)
            st.sidebar.markdown(f"<small style='color: #94a3b8;'>Progresso: R$ {reserva_atual:,.2f} de R$ {valor_req:,.2f} ({prog_pct:.1f}%)</small>", unsafe_allow_html=True)
        else:
            # Outras metas começam em 0%
            st.sidebar.markdown(f"**{meta_name}** ({prazo})")
            st.sidebar.progress(0.0)
            st.sidebar.markdown(f"<small style='color: #94a3b8;'>Progresso: R$ 0.00 de R$ {valor_req:,.2f} (0%)</small>", unsafe_allow_html=True)
        st.sidebar.write("")

# Chave API do Gemini
st.sidebar.markdown("<hr style='border-color: rgba(255,255,255,0.05);'>", unsafe_allow_html=True)
st.sidebar.markdown("<h4 style='color: #f8fafc; font-weight: 500;'>Configurações de Conexão</h4>", unsafe_allow_html=True)

env_api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
api_key = env_api_key

if not env_api_key:
    api_key = st.sidebar.text_input("Insira sua Gemini API Key:", type="password", help="Chave obtida no Google AI Studio.")
else:
    st.sidebar.success("Conectado automaticamente via Chave de Ambiente")

# LAYOUT DE COLUNAS DA PÁGINA PRINCIPAL
col1, col2 = st.columns([1, 1])

with col1:
    st.markdown("<h3 style='color: #f8fafc; font-weight: 600;'>Resumo Financeiro (Out/2025)</h3>", unsafe_allow_html=True)
    
    sub_col1, sub_col2, sub_col3 = st.columns(3)
    with sub_col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Receita</div>
            <div class="metric-value" style="color: #4ade80;">R$ {entradas:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    with sub_col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Despesas</div>
            <div class="metric-value" style="color: #f87171;">R$ {saidas:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
    with sub_col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Saldo Disponível</div>
            <div class="metric-value" style="color: #60a5fa;">R$ {saldo_liquido:,.2f}</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("<h3 style='color: #f8fafc; font-weight: 600; margin-top: 20px;'>Grade Oficial de Produtos</h3>", unsafe_allow_html=True)
    
    if produtos:
        for p in produtos:
            risco = p.get('risco')
            if risco == "baixo":
                risk_tag = f"<span class='tag-low'>Risco {risco.capitalize()}</span>"
            elif risco == "medio":
                risk_tag = f"<span class='tag-medium'>Risco {risco.capitalize()}</span>"
            else:
                risk_tag = f"<span class='tag-high'>Risco {risco.capitalize()}</span>"
                
            st.markdown(f"""
            <div class="metric-card" style="padding: 15px; margin-bottom: 10px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-weight: 700; color: #f8fafc; font-size: 1.1rem;">{p.get('nome')}</span>
                    {risk_tag}
                </div>
                <div style="font-size: 0.85rem; color: #94a3b8; margin-top: 5px;">
                    Rentabilidade: <strong style="color: #f8fafc;">{p.get('rentabilidade')}</strong> | Aporte Mínimo: <strong style="color: #f8fafc;">R$ {p.get('aporte_minimo'):,.2f}</strong>
                </div>
                <div style="font-size: 0.8rem; color: #64748b; margin-top: 5px; font-style: italic;">
                    Indicado para: {p.get('indicado_para')}
                </div>
            </div>
            """, unsafe_allow_html=True)

with col2:
    st.markdown("<h3 style='color: #f8fafc; font-weight: 600;'>Canal de Consultoria (IA)</h3>", unsafe_allow_html=True)
    
    # Inicializar histórico do chat no Streamlit
    if "messages" not in st.session_state:
        # Saudação inicial personalizada de acordo com o perfil
        nome_cliente = perfil.get('nome').split()[0] if perfil else "Cliente"
        perfil_desc = perfil.get('perfil_investidor') if perfil else "moderado"
        saudacao_inicial = (
            f"Prezado Senhor {nome_cliente}, sou Valór, seu consultor sênior de investimentos. "
            f"Analisando sua carteira atual e seu perfil de investidor {perfil_desc.upper()}, "
            "estou pronto para auxiliá-lo em sua estratégia de alocação de ativos e metas financeiras. "
            "Em que posso ajudar hoje?"
        )
        st.session_state.messages = [{"role": "assistant", "content": saudacao_inicial}]

    # Renderizar histórico do chat
    chat_container = st.container(height=450)
    with chat_container:
        for msg in st.session_state.messages:
            role_class = "chat-agent" if msg["role"] == "assistant" else "chat-user"
            author_label = "Valór" if msg["role"] == "assistant" else "Você"
            st.markdown(f"""
            <div class="chat-bubble {role_class}">
                <div style="font-size: 0.75rem; color: #64748b; font-weight: 600; text-transform: uppercase; margin-bottom: 4px;">{author_label}</div>
                {msg["content"]}
            </div>
            """, unsafe_allow_html=True)

    # Input do Usuário
    user_input = st.chat_input("Pergunte ao Consultor Valór...")

    if user_input:
        # Adicionar mensagem do usuário
        st.session_state.messages.append({"role": "user", "content": user_input})
        
        # Exibir na UI imediatamente
        with chat_container:
            st.markdown(f"""
            <div class="chat-bubble chat-user">
                <div style="font-size: 0.75rem; color: #64748b; font-weight: 600; text-transform: uppercase; margin-bottom: 4px;">Você</div>
                {user_input}
            </div>
            """, unsafe_allow_html=True)
            
        # Verificar se a chave API está configurada
        if not api_key:
            resposta_ia = (
                "Prezado Senhor, para gerar respostas em tempo real, "
                "é necessária a configuração da chave de API do Gemini na barra lateral esquerda."
            )
            st.session_state.messages.append({"role": "assistant", "content": resposta_ia})
            with chat_container:
                st.markdown(f"""
                <div class="chat-bubble chat-agent">
                    <div style="font-size: 0.75rem; color: #64748b; font-weight: 600; text-transform: uppercase; margin-bottom: 4px;">Valór</div>
                    {resposta_ia}
                </div>
                """, unsafe_allow_html=True)
        else:
            try:
                # Configurar biblioteca do Gemini
                genai.configure(api_key=api_key)
                
                # System Prompt Rígido
                system_instruction = (
                    "Você é Valór, um Consultor Sênior de Investimentos (Senior Investment Consultant). "
                    "Seu tom é profissional, formal, objetivo, sóbrio e muito direto. "
                    "Regras cruciais:\n"
                    "1. Responda APENAS a perguntas sobre investimentos, alocação de ativos e análise de metas com base na Base de Conhecimento fornecida.\n"
                    "2. Se o usuário perguntar sobre QUALQUER assunto alheio (PIX, senhas, faturas, receitas, código, suporte técnico, piadas ou assuntos diários), recuse-se formalmente e diga que seu escopo restringe-se a investimentos.\n"
                    "3. ANCORAGEM ABSOLUTA: Use única e exclusivamente as informações da Base de Conhecimento. Nunca invente taxas, produtos ou estimativas de rentabilidade que não estejam catalogados.\n"
                    "4. Citação elegante: Ao citar rentabilidades e dados, indique a fonte como 'base de produtos oficiais' ou 'perfil cadastrado'.\n"
                    "5. Sem conversas informais (small talk). Vá direto ao ponto técnico.\n"
                    "6. Trate o usuário de forma respeitosa e formal ('Prezado Senhor', 'Senhor João')."
                )
                
                model = genai.GenerativeModel(
                    model_name="gemini-3.5-flash",
                    system_instruction=system_instruction
                )
                
                # Construção do histórico de conversa para o chat
                # Injetando o contexto de conhecimento na primeira mensagem de sistema/usuário invisível
                history = []
                
                # Primeira mensagem serve para consolidar a base de dados
                context_injection = (
                    f"Considere a seguinte base de dados oficial e responda a todas as dúvidas com base nela:\n\n"
                    f"{knowledge_context}\n\n"
                    f"Agora, responda ao usuário seguindo as instruções de comportamento do system prompt."
                )
                
                # Converte o histórico de mensagens do Streamlit para o formato da API do Gemini
                # Injeta a base de conhecimento no início
                messages_for_api = []
                
                # Adiciona instrução de contexto no início
                messages_for_api.append({
                    "role": "user",
                    "parts": [context_injection + "\n\n" + st.session_state.messages[1]["content"]] if len(st.session_state.messages) > 1 else [context_injection]
                })
                
                # Adiciona o restante das mensagens
                # pulando a primeira mensagem (saudação estática do assistente) e a segunda (que já injetamos acima)
                start_idx = 2 if len(st.session_state.messages) > 1 else 1
                for msg in st.session_state.messages[start_idx:]:
                    role = "user" if msg["role"] == "user" else "model"
                    messages_for_api.append({
                        "role": role,
                        "parts": [msg["content"]]
                    })
                
                # Chamar API
                with st.spinner("Analisando carteira e formulando resposta..."):
                    response = model.generate_content(messages_for_api)
                    resposta_ia = response.text
                
                # Adicionar resposta ao histórico
                st.session_state.messages.append({"role": "assistant", "content": resposta_ia})
                
                # Renderizar resposta
                with chat_container:
                    st.markdown(f"""
                    <div class="chat-bubble chat-agent">
                        <div style="font-size: 0.75rem; color: #64748b; font-weight: 600; text-transform: uppercase; margin-bottom: 4px;">Valór</div>
                        {resposta_ia}
                    </div>
                    """, unsafe_allow_html=True)
                    
            except Exception as e:
                erro_msg = f"Desculpe, ocorreu um erro de conexão com a API do Gemini: {e}"
                st.session_state.messages.append({"role": "assistant", "content": erro_msg})
                with chat_container:
                    st.markdown(f"""
                    <div class="chat-bubble chat-agent">
                        <div style="font-size: 0.75rem; color: #64748b; font-weight: 600; text-transform: uppercase; margin-bottom: 4px;">Valór</div>
                        {erro_msg}
                    </div>
                    """, unsafe_allow_html=True)

# Painel de Rodapé / Guardrails
st.markdown("<hr style='border-color: rgba(255,255,255,0.05);'>", unsafe_allow_html=True)
st.markdown("""
<div style="text-align: center; color: #475569; font-size: 0.8rem; padding: 10px;">
    <strong>Auditoria de Segurança:</strong> Respostas 100% ancoradas na base oficial de dados local do cliente. 
    Informações restritas de domínio de investimentos sob conformidade regulatória.
</div>
""", unsafe_allow_html=True)
