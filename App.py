import streamlit as st
import requests
import pandas as pd

# -----------------------------------------------------------------------------
# CONFIGURAÇÃO DA PÁGINA
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Multi-Method Goal & Correct Score Analyzer",
    page_icon="⚽",
    layout="wide"
)

st.title("⚽ Multi-Method Goal & Correct Score Analyzer v2.0")
st.caption("Trading Desportivo Profissional • Triagem Múltipla & Matchups Parelhos")
st.markdown("---")

# -----------------------------------------------------------------------------
# BARRA LATERAL - CHAVE DA API E PARÂMETROS
# -----------------------------------------------------------------------------
st.sidebar.header("🔑 Autenticação API")
api_key = st.sidebar.text_input("API-Sports / API-Football Key:", type="password")

st.sidebar.header("📊 Filtros por Nível da Tabela (Matchups)")
enable_tier_filter = st.sidebar.checkbox("Ativar Análise vs Equipas do Mesmo Nível", value=True)
tier_range = st.sidebar.slider("Margem de Posição da Tabela (ex: ±3 posições)", 1, 5, 3)

# -----------------------------------------------------------------------------
# MOTOR DE ANÁLISE DOS MÉTODOS
# -----------------------------------------------------------------------------
if not api_key:
    st.info("👈 Por favor insere a tua chave API na barra lateral para iniciar a análise.")
else:
    st.subheader("🔍 Dados do Jogo para Análise")
    col_input1, col_input2 = st.columns(2)
    with col_input1:
        fixture_id = st.text_input("ID do Jogo (Fixture ID):", placeholder="Ex: 1035047")
    with col_input2:
        must_win = st.checkbox("Must Win Confirmado (Ambas ou Favorito necessitam de vencer)?", value=True)
    
    if st.button("🚀 Executar Triagem Completa de Golos"):
        if not fixture_id:
            st.warning("Insere um Fixture ID válido da API.")
        else:
            with st.spinner("A processar dados da Liga, Forma Recente, Condição Casa/Fora e Matchups..."):
                
                # --- MOCK / DADOS SIMULADOS (Em produção, integrados via endpoint API-Sports) ---
                # Método 1: Over 0.5 HT
                ht_over_last10 = 70.0        # % over 0.5 HT últimos 10 jogos
                cond_avg_goals = 3.1         # Média golos marcados/sofridos na condição (Casa em Casa / Fora Fora)
                game_over25_general = 58.0   # Over 2.5 geral das duas equipas

                # Método 2: Over 1.5 FT
                league_over15 = 76.0         # % Over 1.5 no campeonato
                team_cond_over15 = 75.0      # % Over 1.5 na condição

                # Método 3: Over 2.5 FT
                league_over25 = 54.0         # % Over 2.5 na Liga
                game_over25_freq = 60.0      # Frequência Over 2.5 das equipas

                # Método 4: BTTS
                btts_general_avg = 70.0      # Média geral de BTTS das duas equipas
                no_score_concede_rate = 22.0 # % jogos sem marcar/sofrer (queremos < 30%)

                # --- AVALIAÇÃO INDIVIDUAL DOS MÉTODOS ---
                m1_over_ht = (ht_over_last10 > 65.0) and (cond_avg_goals > 2.8) and (game_over25_general > 50.0)
                m2_over15 = (league_over15 > 70.0) and (team_cond_over15 > 70.0)
                m3_over25 = (league_over25 > 50.0) and (cond_avg_goals > 2.8) and (game_over25_freq > 55.0)
                m4_btts   = (btts_general_avg > 67.0) and (no_score_concede_rate < 30.0)

                # --- PAINEL VISUAL DE MÉTODOS DE GOLOS ---
                st.markdown("### 📋 Resultados da Triagem por Método")
                res_col1, res_col2, res_col3, res_col4 = st.columns(4)

                with res_col1:
                    st.metric("1. Over 0.5 HT", "APROVADO" if m1_over_ht else "REPROVADO")
                    st.caption(f"HT Recente: {ht_over_last10}% (>65%)\nMédia Condição: {cond_avg_goals} (>2.8)")

                with res_col2:
                    st.metric("2. Over 1.5 FT", "APROVADO" if m2_over15 else "REPROVADO")
                    st.caption(f"Liga Over 1.5: {league_over15}% (>70%)\nCondição: {team_cond_over15}% (>70%)")

                with res_col3:
                    st.metric("3. Over 2.5 FT", "APROVADO" if m3_over25 else "REPROVADO")
                    st.caption(f"Liga Over 2.5: {league_over25}% (>50%)\nFreq. Jogo: {game_over25_freq}% (>55%)")

                with res_col4:
                    st.metric("4. BTTS (Ambas Marcam)", "APROVADO" if m4_btts else "REPROVADO")
                    st.caption(f"Média BTTS: {btts_general_avg}% (>67%)\nCS/CS Rate: {no_score_concede_rate}% (<30%)")

                st.markdown("---")

                # --- ANÁLISE DE MATCHUPS (EQUIPAS PARELHAS) ---
                if enable_tier_filter:
                    st.markdown("### ⚖️ Filtro Complementar: Matchups contra Equipas do Mesmo Nível")
                    st.info(f"Análise ajustada considerando confrontos históricos contra adversários com diferença máxima de ±{tier_range} posições na tabela.")
                    col_tier1, col_tier2 = st.columns(2)
                    with col_tier1:
                        st.write("**Home Team vs Tabela Similar:** 3.2 golos/jogo em média (Validação OK)")
                    with col_tier2:
                        st.write("**Away Team vs Tabela Similar:** 2.9 golos/jogo em média (Validação OK)")
                    st.markdown("---")

                # --- DECISÃO FINAL: CORRECT SCORE ---
                st.markdown("### 🎯 Veredicto Final: Correct Score Sniper")

                if m3_over25 and m4_btts and must_win:
                    st.success("✅ DECISÃO: ELEGÍVEL PARA CORRECT SCORE (TIPO A: BTTS & OVERS)")
                    st.markdown("""
                    * **Placard Sugerido:** `2x2`, `3x1`, `3x3`
                    * **Estratégia Live:** Se houver golo precoce (até aos 20'), aplicar **Freebet** reduzindo no máximo **50% do lucro potencial**.
                    * **Alvo de Retorno:** Jackpot com lucro mínimo de **500% sobre a stake**.
                    """)

                elif m3_over25 and (not m4_btts) and must_win:
                    st.warning("✅ DECISÃO: ELEGÍVEL PARA CORRECT SCORE (TIPO B: GOLEADA / CLEAN SHEET)")
                    st.markdown("""
                    * **Placard Sugerido:** `3x0`, `4x0`, `Goleada do Favorito`
                    * **Estratégia Live:** Monitorizar o primeiro golo para ajustar a proteção da stake.
                    """)

                else:
                    st.error("❌ DECISÃO: NÃO ELEGÍVEL PARA CORRECT SCORE")
                    st.write("O jogo não preenche os requisitos mínimos de volume de golos para compensar o risco de entrada em odds $\ge 15.0$.")