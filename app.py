import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine

       
# CONFIG
      
# API_KEY = "086d65145fmsh822c86477c34c7bp1bd3aejsn7967f06918f5"
API_KEY = "5147efa9cdmsh863d363d3f735b4p1d3a9ajsn03255a7dddbd"
BASE_URL = "https://cricbuzz-cricket.p.rapidapi.com"

HEADERS = {
    "X-RapidAPI-Key": API_KEY,
    "X-RapidAPI-Host": "cricbuzz-cricket.p.rapidapi.com"
}

engine = create_engine("sqlite:///cricket.db")

st.set_page_config(page_title="Cricbuzz Pro Dashboard", layout="wide")

       
# CSS
       
st.markdown("""
<style>
.main {
    background: linear-gradient(to right, #0f2027, #203a43, #2c5364);
    color: white;
}
.card {
    padding: 20px;
    border-radius: 15px;
    background: #1e293b;
    box-shadow: 0 4px 20px rgba(0,0,0,0.4);
    margin-bottom: 10px;
}
</style>
""", unsafe_allow_html=True)

# st.markdown("""
# <style>
# /* Main background */
# .main {
#     background: #f5f7fb;
#     color: #1f2937;
# }

# /* Card styling */
# .card {
#     padding: 20px;
#     border-radius: 12px;
#     background: #ffffff;
#     border: 1px solid #e5e7eb;
#     box-shadow: 0 2px 10px rgba(0,0,0,0.05);
#     margin-bottom: 12px;
# }

# /* Headers */
# h1, h2, h3 {
#     color: #111827;
# }

# /* Buttons */
# .stButton>button {
#     background-color: #2563eb;
#     color: white;
#     border-radius: 8px;
#     border: none;
#     padding: 8px 16px;
# }

# .stButton>button:hover {
#     background-color: #1d4ed8;
# }

# /* Metrics */
# [data-testid="stMetric"] {
#     background-color: #ffffff;
#     border: 1px solid #e5e7eb;
#     padding: 10px;
#     border-radius: 10px;
# }

# /* Sidebar */
# section[data-testid="stSidebar"] {
#     background-color: #ffffff;
#     border-right: 1px solid #e5e7eb;
# }
# </style>
# """, unsafe_allow_html=True)
       
# API FUNCTIONS
       
@st.cache_data(ttl=60)
def fetch(endpoint):
    try:
        url = f"{BASE_URL}{endpoint}"
        res = requests.get(url, headers=HEADERS, timeout=10)
        res.raise_for_status()
        return res.json()
    except Exception as e:
        st.error(f"API Error: {e}")
        return {}

def get_live_matches():
    return fetch("/matches/v1/live")

def get_scorecard(match_id):
    return fetch(f"/mcenter/v1/{match_id}/scard")

       
# PROCESS DATA
       
def process_matches(data):
    matches = []

    for match_type in data.get("typeMatches", []):
        for series in match_type.get("seriesMatches", []):
            wrapper = series.get("seriesAdWrapper")

            if wrapper:
                for m in wrapper.get("matches", []):
                    info = m.get("matchInfo", {})

                    matches.append({
                        "match_id": info.get("matchId"),
                        "team1": info.get("team1", {}).get("teamName"),
                        "team2": info.get("team2", {}).get("teamName"),
                        "status": info.get("status"),
                        "format": info.get("matchFormat"),
                        "date": info.get("startDate"),
                        "venue": info.get("venueInfo", {}).get("ground"),
                        "city": info.get("venueInfo", {}).get("city"),
                    })

    return pd.DataFrame(matches)

       
# DATABASE
       
def save_matches(df):
    df.to_sql("matches", con=engine, if_exists="replace", index=False)

def load_matches():
    try:
        return pd.read_sql("SELECT * FROM matches", con=engine)
    except:
        return pd.DataFrame()

       
# SCORECARD FUNCTION
       
def display_scorecard(score):
    try:
        if not score:
            st.error("No data returned from API")
            return

        header = score.get("matchHeader", {})

        team1 = header.get("team1", {}).get("name", "Team 1")
        team2 = header.get("team2", {}).get("name", "Team 2")

        st.subheader(f"{team1} 🆚 {team2}")

               
        # MATCH SCORE (BEST DATA)
               
        match_score = score.get("matchScore")

        if match_score:
            t1 = match_score.get("team1Score", {})
            t2 = match_score.get("team2Score", {})

            def fmt(s):
                if not s:
                    return "Yet to bat"
                i = s.get("inngs1", {})
                return f"{i.get('runs', 0)}/{i.get('wickets', 0)} ({i.get('overs', 0)} ov)"

            st.success(f"{team1}: {fmt(t1)}")
            st.success(f"{team2}: {fmt(t2)}")
            return

               
        # MINISCORE (LIVE)
               
        mini = score.get("miniscore")

        if mini:
            st.info("Live Score")

            team = mini.get("batTeam", {}).get("teamName", "Unknown")
            runs = mini.get("runs", 0)
            wkts = mini.get("wickets", 0)
            overs = mini.get("overs", 0)

            st.success(f"{team}: {runs}/{wkts} ({overs} ov)")

            # Optional: Run Rate
            try:
                rr = round(int(runs) / float(overs), 2)
                st.write(f"Run Rate: {rr}")
            except:
                pass

            return

               
        # NO SCORE AVAILABLE
               
        st.warning("Match not started OR score not available")

    except Exception as e:
        st.error(f"Error: {e}")

       
# SIDEBAR
       
st.sidebar.title("Cricbuzz Pro")

page = st.sidebar.radio("Navigate", [
    "Home",
    "Live Matches",
    "Analytics",
    "Venue",
    "SQL Insights", 
    "CRUD"
])

       
# HOME
       
if page == "Home":
    st.title("Cricbuzz LiveStats Pro")
    st.markdown("### Real-Time Cricket Intelligence Platform")

    col1, col2, col3 = st.columns(3)
    col1.markdown('<div class="card">Live Match Tracking</div>', unsafe_allow_html=True)
    col2.markdown('<div class="card">Analytics</div>', unsafe_allow_html=True)
    col3.markdown('<div class="card">Venue Insights</div>', unsafe_allow_html=True)

    st.markdown("---")
    st.image("https://images.unsplash.com/photo-1540747913346-19e32dc3e97e")

       
# LIVE MATCHES (UPDATED)
       
elif page == "Live Matches":
    st.title("Live Matches")

    data = get_live_matches()
    df = process_matches(data)

    if df.empty:
        st.warning("No live matches")
    else:
        save_matches(df)

        for _, row in df.iterrows():

            st.markdown(f"""
            <div class="card">
            <h3>{row['team1']} v/s {row['team2']}</h3>
            <p>{row['status']}</p>
            </div>
            """, unsafe_allow_html=True)

            # ALWAYS FETCH SCORE
            score = get_scorecard(row["match_id"])

                   
            # LIVE SCORE (ALWAYS SHOW)
                   
            mini = score.get("miniscore", {})

            if mini:
                team = mini.get("batTeam", {}).get("teamName", "")
                runs = mini.get("runs", 0)
                wkts = mini.get("wickets", 0)
                overs = mini.get("overs", 0)

                st.markdown(f"""
                <div style="background:#111827;padding:15px;border-radius:10px;margin-top:5px">
                <h3 style="color:#22c55e;">{team} - {runs}/{wkts} ({overs} ov)</h3>
                </div>
                """, unsafe_allow_html=True)

                # Run Rate
                try:
                    rr = round(int(runs) / float(overs), 2)
                    st.info(f"Run Rate: {rr}")
                except:
                    pass

            else:
                st.warning("Match not started")

                   
            # FULL SCORECARD (EXPANDER)
                   
            with st.expander("Detailed Scorecard"):
                display_scorecard(score)

       
# ANALYTICS
       
elif page == "Analytics":
    st.title("Data Analytics")

    df = load_matches()

    if df.empty:
        st.warning("No data")
    else:
        col1, col2, col3 = st.columns(3)
        col1.metric("Matches", len(df))
        col2.metric("Teams", df["team1"].nunique())
        col3.metric("Formats", df["format"].nunique())

        fig = px.bar(df, x="team1", title="Matches per Team")
        st.plotly_chart(fig, use_container_width=True)

       
# VENUE
       
elif page == "Venue":
    st.title("Venue Analytics")

    df = load_matches()

    if df.empty:
        st.warning("No data")
    else:
        fig = px.bar(df, x="venue", title="Matches per Venue")
        st.plotly_chart(fig)

        fig2 = px.pie(df, names="city", title="City Distribution")
        st.plotly_chart(fig2)


       
# SQL QUERY PAGE
       
elif page == "SQL Insights":
    st.title("SQL Analytics (25 Queries)")

    df = load_matches()

    if df.empty:
        st.warning("No data available. Go to Live Matches first.")
    else:
        st.dataframe(df, use_container_width=True)

        query_options = {
            "1. Total Matches": "SELECT COUNT(*) as total_matches FROM matches",

            "2. Unique Teams": """
                SELECT COUNT(DISTINCT team1) + COUNT(DISTINCT team2) as unique_teams FROM matches
            """,

            "3. Matches per Team": """
                SELECT team1 as team, COUNT(*) as matches FROM matches
                GROUP BY team1 ORDER BY matches DESC
            """,

            "4. Matches by Format": """
                SELECT format, COUNT(*) as total FROM matches
                GROUP BY format
            """,

            "5. Matches per City": """
                SELECT city, COUNT(*) as total FROM matches
                GROUP BY city ORDER BY total DESC
            """,

            "6. Matches per Venue": """
                SELECT venue, COUNT(*) as total FROM matches
                GROUP BY venue ORDER BY total DESC
            """,

            "7. Latest Matches": """
                SELECT * FROM matches ORDER BY date DESC LIMIT 5
            """,

            "8. Matches between specific teams": """
                SELECT * FROM matches
                WHERE team1='India' OR team2='India'
            """,

            "9. Count matches per format": """
                SELECT format, COUNT(*) as count FROM matches GROUP BY format
            """,

            "10. Distinct Cities": """
                SELECT DISTINCT city FROM matches
            """,

            "11. Distinct Venues": """
                SELECT DISTINCT venue FROM matches
            """,

            "12. Team appearances": """
                SELECT team1, COUNT(*) FROM matches GROUP BY team1
            """,

            "13. Matches sorted by city": """
                SELECT * FROM matches ORDER BY city
            """,

            "14. Matches sorted by venue": """
                SELECT * FROM matches ORDER BY venue
            """,

            "15. Count matches where status contains 'won'": """
                SELECT COUNT(*) FROM matches WHERE status LIKE '%won%'
            """,

            "16. Matches played in India": """
                SELECT * FROM matches WHERE city LIKE '%India%'
            """,

            "17. Matches per day": """
                SELECT date, COUNT(*) FROM matches GROUP BY date
            """,

            "18. Team1 frequency": """
                SELECT team1, COUNT(*) FROM matches GROUP BY team1 ORDER BY COUNT(*) DESC
            """,

            "19. Team2 frequency": """
                SELECT team2, COUNT(*) FROM matches GROUP BY team2 ORDER BY COUNT(*) DESC
            """,

            "20. Combined team frequency": """
                SELECT team, COUNT(*) FROM (
                    SELECT team1 as team FROM matches
                    UNION ALL
                    SELECT team2 FROM matches
                ) GROUP BY team ORDER BY COUNT(*) DESC
            """,

            "21. Matches with venue NULL": """
                SELECT * FROM matches WHERE venue IS NULL
            """,

            "22. Matches with city NULL": """
                SELECT * FROM matches WHERE city IS NULL
            """,

            "23. Matches played between 2 teams": """
                SELECT team1, team2, COUNT(*) FROM matches
                GROUP BY team1, team2
            """,

            "24. Earliest match": """
                SELECT * FROM matches ORDER BY date ASC LIMIT 1
            """,

            "25. Latest match": """
                SELECT * FROM matches ORDER BY date DESC LIMIT 1
            """
        }

        selected_query = st.selectbox("Select Query", list(query_options.keys()))

        if st.button("Run Query"):
            try:
                result = pd.read_sql(query_options[selected_query], engine)

                st.success("Query executed successfully")
                st.dataframe(result, use_container_width=True)

                       
                # AUTO CHART GENERATION
                       

                if len(result.columns) >= 2:

                    col1 = result.columns[0]
                    col2 = result.columns[1]

                    # Try converting second column to numeric
                    try:
                        result[col2] = pd.to_numeric(result[col2])
                        numeric = True
                    except:
                        numeric = False

                    if numeric:
                        st.subheader("Chart Visualization")

                        chart_type = st.selectbox(
                            "Choose Chart Type",
                            ["Bar Chart", "Pie Chart", "Line Chart"]
                        )

                        if chart_type == "Bar Chart":
                            fig = px.bar(result, x=col1, y=col2, title=selected_query)
                            st.plotly_chart(fig, use_container_width=True)

                        elif chart_type == "Pie Chart":
                            fig = px.pie(result, names=col1, values=col2, title=selected_query)
                            st.plotly_chart(fig, use_container_width=True)

                        elif chart_type == "Line Chart":
                            fig = px.line(result, x=col1, y=col2, title=selected_query)
                            st.plotly_chart(fig, use_container_width=True)

                    else:
                        st.info("Cannot generate chart (non-numeric data)")

                elif len(result.columns) == 1:
                    st.info("Single value result — chart not applicable")

                else:
                    st.warning("No data to visualize")

            except Exception as e:
                st.error(f"Error: {e}")


       
# CRUD
       
elif page == "CRUD":
    st.title("CRUD Operations")

    df = load_matches()

           
    # CREATE
           
    st.subheader("Add New Match")

    with st.form("add_form"):
        team1 = st.text_input("Team 1")
        team2 = st.text_input("Team 2")
        status = st.text_input("Status")
        format_ = st.text_input("Format")
        venue = st.text_input("Venue")
        city = st.text_input("City")

        submit = st.form_submit_button("Add Match")

        if submit:
            new_data = pd.DataFrame([{
                "match_id": int(pd.Timestamp.now().timestamp()),  # unique id
                "team1": team1,
                "team2": team2,
                "status": status,
                "format": format_,
                "date": str(pd.Timestamp.now()),
                "venue": venue,
                "city": city
            }])

            new_data.to_sql("matches", con=engine, if_exists="append", index=False)
            st.success("Match added successfully")

    st.markdown("---")

           
    # READ
           
    st.subheader("View Matches")
    st.dataframe(df, use_container_width=True)

    st.markdown("---")

           
    # UPDATE
           
    st.subheader("Update Match")

    if not df.empty:
        match_ids = df["match_id"].tolist()
        selected_id = st.selectbox("Select Match ID to Update", match_ids)

        selected_row = df[df["match_id"] == selected_id].iloc[0]

        with st.form("update_form"):
            team1_u = st.text_input("Team 1", selected_row["team1"])
            team2_u = st.text_input("Team 2", selected_row["team2"])
            status_u = st.text_input("Status", selected_row["status"])
            format_u = st.text_input("Format", selected_row["format"])
            venue_u = st.text_input("Venue", selected_row["venue"])
            city_u = st.text_input("City", selected_row["city"])

            update_btn = st.form_submit_button("Update Match")

            if update_btn:
                conn = engine.connect()
                conn.execute(f"""
                    UPDATE matches
                    SET team1='{team1_u}',
                        team2='{team2_u}',
                        status='{status_u}',
                        format='{format_u}',
                        venue='{venue_u}',
                        city='{city_u}'
                    WHERE match_id={selected_id}
                """)
                conn.close()

                st.success("Match updated successfully")

    else:
        st.warning("No data available to update")

    st.markdown("---")

           
    # DELETE
           
    st.subheader("Delete Match")

    if not df.empty:
        delete_id = st.selectbox("Select Match ID to Delete", df["match_id"])

        if st.button("Delete Match"):
            conn = engine.connect()
            conn.execute(f"DELETE FROM matches WHERE match_id={delete_id}")
            conn.close()

            st.success("Match deleted successfully")

    else:
        st.warning("No data available to delete")
