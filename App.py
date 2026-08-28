
import streamlit as st
import requests
import pandas as pd
from datetime import date

# -----------------------------------------------------------------------------
# CONFIGURAÇÃO DA PÁGINA
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="Correct Score & Goal Sniper Pro",
    page_icon="⚽",
    layout="wide"
)

st.title("⚽ Correct Score & Goal Sniper Pro v2.2")
st.caption("Trading Desportivo Profissional • Triagem Automática por Equipas e Ligas")
st.markdown("---")

# -----------------------------------------------------------------------------
# BARRA LATERAL - PAINEL DE CONTROLO
# -----------------------------------------------------------------------------
st.sidebar.header("🔑 Autenticação API")
api_key = st.sidebar.text_input("API-Sports Key:", type="password")

st.sidebar.header("📅 Seleção do Jogo")
selected_date = st.sidebar.date_input("Data dos Jogos:", date.today())

# Lista Expandida de Ligas Principais e Secundárias (IDs API-Football)
LEAGUES = {
    # Portugal
    "Liga Portugal": 94,
    "Liga Portugal 2": 95,
    # Inglaterra
    "Premier League (Inglaterra)": 39,
    "Championship (Inglaterra)": 40,
    "League One (Inglaterra)": 41,
    # Holanda / Bélgica / Alemanha
    "Eredivisie (Holanda)": 88,
    "Eerste Divisie (Holanda - Over)": 89,
    "Jupiler Pro League (Bélgica)": 144,
    "Bundesliga (Alemanha)": 78,
    "2. Bundesliga (Alemanha)": 79,
    # Espanha / Itália / França
    "La Liga (Espanha)": 140,
    "La Liga 2 (Espanha)": 141,
    "Serie A (Itália)": 135,
    "Ligue 1 (França)": 61,
    # Outras Ligas Europeias de Alto Volume
    "Bundesliga (Áustria)": 218,
    "Super League (Suíça)": 207,
    "Eliteserien (Noruega)": 103,
    "Allsvenskan (Suécia)": 113,
    "Superliga (Dinamarca)": 119,
    "Premiership (Escócia)": 179,
    # Competições Europeias & América
    "Champions League": 2,
    "Europa League": 3,
    "Brasileirão Série A": 71
}

selected_league_name = st.sidebar.selectbox("Selecionar Competição:", list(LEAGUES.keys()))
selected_league_id = LEAGUES[selected_league_name]

# -----------------------------------------------------------------------------
# FUNÇÃO DE CHAMADA À API
# -----------------------------------------------------------------------------
def get_fixtures(api_key, league_id, game_date):
    url = f"https://v3.football.api-sports.io/fixtures?league={league_id}&season=2026&date={game_date}"
    headers = {"x-apisports-key": api_key}
    try:
        res = requests.get(url, headers=headers)
        if res.status_code == 200:
            data = res.json()
            return data.get("response", [])
        return []
    except Exception as e:
        st.error(f"Erro de ligação: {e}")
        return []

# -----------------------------------------------------------------------------
# CORPO PRINCIPAL
# -----------------------------------------------------------------------------
if not api_key:
    st.info("👈 Insere a tua chave da API na barra lateral para carregar a lista de jogos do dia.")
else:
    fixtures = get_fixtures(api_key, selected_league_id, selected_date)
    
    if not fixtures:
        st.warning(f"Sem jogos agendados na API para {selected_league_name} na data {selected_date}.")
        st.info("💡 Exemplo de demonstração de seleção por equipas:")
        
        games_list = ["SL Benfica vs SC Braga", "Sporting CP vs FC Porto", "Vitória SC vs Rio Ave"]
        selected_game = st.selectbox("Escolher Jogo do Dia:", games_list)
        must_win = st.checkbox("Must Win Confirmado para o Favorito ou Ambas?", value=True)
        
        home_team, away_team = selected_game.split(" vs ")
        fixture_id_demo = "1035047"
    else:
        # Puxa os nomes reais das equipas a partir da API
        games_dict = {f"{f['teams']['home']['name']} vs {f['teams']['away']['name']}": f['fixture']['id'] for f in fixtures}
        selected_game = st.selectbox("Escolher Jogo do Dia:", list(games_dict.keys()))
        must_win = st.checkbox("Must Win Confirmado para o Favorito ou Ambas?", value=True)
        
        home_team, away_team = selected_game.split(" vs ")
        fixture_id_demo = games_dict[selected_game]

    if st.button(f"🚀 Analisar {selected_game}"):
        with st.spinner(f"A analisar métricas de {home_team} vs {away_team}..."):
            
            # Métricas de Demonstração
            ht_over_last10 = 70.0        
            cond_avg_goals = 3.1         
            game_over25_general = 58.0   

            league_over15 = 76.0         
            team_cond_over15 = 75.0      

            league_over25 = 54.0         
            game_over25_freq = 60.0      

            btts_general_avg = 70.0      
            no_score_concede_rate = 22.0 

            # Validação dos Métodos
            m1_over_ht = (ht_over_last10 > 65.0) and (cond_avg_goals > 2.8) and (game_over25_general > 50.0)
            m2_over15 = (league_over15 > 70.0) and (team_cond_over15 > 70.0)
            m3_over25 = (league_over25 > 50.0) and (cond_avg_goals > 2.8) and (game_over25_freq > 55.0)
            m4_btts   = (btts_general_avg > 67.0) and (no_score_concede_rate < 30.0)

            # HEADER DO JOGO
            st.markdown(f"## ⚔️ {home_team}  —VS—  {away_team}")
            st.caption(f"Competição: {selected_league_name} | ID Interno: {fixture_id_demo}")
            st.markdown("---")

            # PAINEL DE MÉTODOS DE GOLOS
            st.markdown("### 📋 Triagem dos 4 Métodos de Golos")
            c1, c2, c3, c4 = st.columns(4)

            with c1:
                st.metric("1. Over 0.5 HT", "APROVADO" if m1_over_ht else "REPROVADO")
                st.caption(f"HT Recente: {ht_over_last10}%\nMédia Condição: {cond_avg_goals}")

            with c2:
                st.metric("2. Over 1.5 FT", "APROVADO" if m2_over15 else "REPROVADO")
                st.caption(f"Liga Over 1.5: {league_over15}%\nCondição: {team_cond_over15}%")

            with c3:
                st.metric("3. Over 2.5 FT", "APROVADO" if m3_over25 else "REPROVADO")
                st.caption(f"Liga Over 2.5: {league_over25}%\nFreq. Jogo: {game_over25_freq}%")

            with c4:
                st.metric("4. BTTS (Ambas Marcam)", "APROVADO" if m4_btts else "REPROVADO")
                st.caption(f"Média BTTS: {btts_general_avg}%\nSem Sofrer/Marcar: {no_score_concede_rate}%")

            st.markdown("---")

            # VEREDICTO CORRECT SCORE
            st.markdown("### 🎯 Decisão Final: Correct Score Sniper")

            if m3_over25 and m4_btts and must_win:
                st.success(f"✅ DECISÃO: ELEGÍVEL PARA CORRECT SCORE ({home_team} vs {away_team})")
                st.markdown("""
                * **Tipologia Recomendada:** Placard Ambas Marcam (`2x2`, `3x1`, `3x3`)
                * **Gestão Live:** Se houver golo precoce (até aos 20'), aplicar **Freebet** reduzindo no máximo **50% do lucro potencial**.
                * **Alvo de Retorno:** Jackpot $\ge$ 500% sobre a stake.
                """)
            elif m3_over25 and (not m4_btts) and must_win:
                st.warning(f"✅ DECISÃO: ELEGÍVEL PARA GOLEADA / CLEAN SHEET ({home_team} vs {away_team})")
                st.markdown("""
                * **Tipologia Recomendada:** Goleada do Favorito (`3x0`, `4x0`)
                * **Gestão Live:** Ajustar proteção mediante o controlo do jogo.
                """)
            else:
                st.error("❌ DECISÃO: NÃO ELEGÍVEL PARA CORRECT SCORE")
                st.write("Volume de golos insuficiente para a taxa de acerto do método.")
