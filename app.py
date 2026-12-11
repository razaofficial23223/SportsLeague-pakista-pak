
import streamlit as st
import sqlite3
import os

st.set_page_config(
    page_title="Sports League Management",
    page_icon="🏆",
    layout="wide"
)

DB_PATH = os.path.join(os.path.dirname(__file__), "sports_league.db")

def get_data(query):
    conn = sqlite3.connect(DB_PATH)
    result = conn.execute(query).fetchone()
    conn.close()
    return result[0] if result else 0

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
[data-testid="stSidebar"] {
    background-color: #10243a;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
.metric-card {
    background: white;
    padding: 22px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🏆 SPORTS LEAGUE")
st.sidebar.caption("Professional Match Center")

page = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Player Registration",
        "Team Management",
        "Match Management",
        "Live Scorecard",
        "Player Performance",
        "Cricket Analytics",
        "Football Analytics",
        "League Standings"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Sports League System v1.0")

if page == "Dashboard":

    st.title("🏆 Sports League Management")
    st.caption("Professional Sports Analytics & Management Platform")

    # Main Statistics
    players = get_data("SELECT COUNT(*) FROM players")[0][0]
    teams = get_data("SELECT COUNT(*) FROM teams")[0][0]
    matches = get_data("SELECT COUNT(*) FROM matches")[0][0]

    completed = get_data(
        "SELECT COUNT(*) FROM matches WHERE status='Completed'"
    )[0][0]

    upcoming = get_data(
        "SELECT COUNT(*) FROM matches WHERE status='Upcoming'"
    )[0][0]

    st.subheader("📊 Platform Overview")

    c1, c2, c3 = st.columns(3)
    c1.metric("👤 Total Players", players)
    c2.metric("🛡️ Total Teams", teams)
    c3.metric("🏆 Total Matches", matches)

    c1, c2 = st.columns(2)
    c1.metric("✅ Completed Matches", completed)
    c2.metric("⏳ Upcoming Matches", upcoming)

    st.divider()

    st.subheader("🏏 Sports Overview")

    cricket = get_data(
        "SELECT COUNT(*) FROM matches WHERE sport='Cricket'"
    )[0][0]

    football = get_data(
        "SELECT COUNT(*) FROM matches WHERE sport='Football'"
    )[0][0]

    c1, c2 = st.columns(2)
    c1.metric("🏏 Cricket Matches", cricket)
    c2.metric("⚽ Football Matches", football)

    st.divider()

    st.subheader("📅 Recent Matches")

    recent = get_data("""
        SELECT tournament, sport, team_a, team_b,
               match_date, status
        FROM matches
        ORDER BY id DESC
        LIMIT 5
    """)

    if recent:
        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True,
            column_config={
                "tournament": "Tournament",
                "sport": "Sport",
                "team_a": "Team A",
                "team_b": "Team B",
                "match_date": "Date",
                "status": "Status"
            }
        )
    else:
        st.info("No matches available. Add your first match!")

    st.divider()

    st.success(
        "Welcome to Sports League Management System! "
        "Use the sidebar to manage your sports activities."
    )

elif page == "Player Registration":
    st.title("👤 Player Registration")
    st.info("Player registration form will be added in the next step.")

elif page == "Team Management":
    st.title("🛡️ Team Management")
    st.info("Team management form will be added in the next step.")

elif page == "Match Management":

    st.title("🏆 Match Management")
    st.caption("Create and manage Cricket & Football matches.")

    sport = st.selectbox("Select Sport", ["Cricket", "Football"])

    teams = get_data(
        "SELECT team_name FROM teams WHERE sport = ?",
        (sport,)
    )

    team_names = [row[0] for row in teams]

    if len(team_names) < 2:
        st.warning("Please add at least 2 teams in Team Management first.")
    else:
        with st.form("match_form"):
            tournament = st.text_input("Tournament Name")
            col1, col2 = st.columns(2)

            with col1:
                team_a = st.selectbox("Team A", team_names)

            with col2:
                team_b = st.selectbox(
                    "Team B",
                    [t for t in team_names if t != team_a]
                )

            match_date = st.date_input("Match Date")
            venue = st.text_input("Venue")

            if sport == "Cricket":
                match_format = st.selectbox(
                    "Match Format", ["T20", "ODI", "Test", "T10", "Custom"]
                )
                total_overs = st.number_input("Total Overs", min_value=1, value=20)
                toss_winner = st.selectbox("Toss Winner", [team_a, team_b])
                toss_decision = st.selectbox("Toss Decision", ["Bat", "Bowl"])
            else:
                match_format = "Football"
                total_overs = 0
                toss_winner = ""
                toss_decision = ""

            submitted = st.form_submit_button("Save Match")

            if submitted:
                if not tournament.strip() or not venue.strip():
                    st.error("Please enter Tournament Name and Venue.")
                else:
                    import uuid
                    match_id = str(uuid.uuid4())[:8]

                    conn = sqlite3.connect(DB_PATH)
                    conn.execute("""
                        INSERT INTO matches
                        (match_id, tournament, sport, team_a, team_b,
                         match_date, venue, format, total_overs,
                         toss_winner, toss_decision, status)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        match_id, tournament, sport, team_a, team_b,
                        str(match_date), venue, match_format, total_overs,
                        toss_winner, toss_decision, "Upcoming"
                    ))
                    conn.commit()
                    conn.close()

                    st.success("Match saved successfully!")
                    st.rerun()

    st.subheader("📋 Saved Matches")
    matches = get_data("SELECT * FROM matches ORDER BY id DESC")

    if matches:
        st.dataframe(matches, use_container_width=True)
    else:
        st.info("No matches added yet.")
elif page == "Live Scorecard":

    st.title("🏏 Live Scorecard")
    st.caption("Update match scores.")

    matches = get_data("""
        SELECT id, match_id, sport, team_a, team_b
        FROM matches
        WHERE status != 'Completed'
        ORDER BY id DESC
    """)

    if not matches:
        st.info("No active matches available. Add a match first.")
    else:
        match_options = {
            f"{m[2]} | {m[3]} vs {m[4]}": m for m in matches
        }

        selected = st.selectbox(
            "Select Match", list(match_options.keys())
        )
        match = match_options[selected]
        match_db_id = match[0]

        st.subheader(f"{match[3]} vs {match[4]}")

        col1, col2 = st.columns(2)

        with col1:
            score_a = st.number_input(
                f"{match[3]} Runs", min_value=0, step=1, key="score_a"
            )
            wickets_a = st.number_input(
                f"{match[3]} Wickets", min_value=0, max_value=10,
                step=1, key="wickets_a"
            )

        with col2:
            score_b = st.number_input(
                f"{match[4]} Runs", min_value=0, step=1, key="score_b"
            )
            wickets_b = st.number_input(
                f"{match[4]} Wickets", min_value=0, max_value=10,
                step=1, key="wickets_b"
            )

        if st.button("💾 Update Live Score"):
            conn = sqlite3.connect(DB_PATH)
            conn.execute("""
                UPDATE matches
                SET team_a_score = ?, team_b_score = ?
                WHERE id = ?
            """, (score_a, score_b, match_db_id))
            conn.commit()
            conn.close()
            st.success("Live score updated successfully!")
            st.rerun()

        st.subheader("📊 Current Score")
        st.write(f"**{match[3]}:** {score_a}/{wickets_a}")
        st.write(f"**{match[4]}:** {score_b}/{wickets_b}")
elif page == "Player Performance":

    st.title("🏅 Player Performance")
    st.caption("Record individual player statistics.")

    sport = st.selectbox(
        "Select Sport", ["Cricket", "Football"]
    )

    players = get_data(
        "SELECT id, name, team FROM players WHERE sport = ?",
        (sport,)
    )

    if not players:
        st.warning("Please register players for this sport first.")
    else:
        player_options = {
            f"{p[1]} - {p[2]}": p[0] for p in players
        }

        selected_player = st.selectbox(
            "Select Player", list(player_options.keys())
        )
        player_id = player_options[selected_player]

        with st.form("performance_form"):

            if sport == "Cricket":
                runs = st.number_input("Runs", min_value=0, step=1)
                balls = st.number_input("Balls Faced", min_value=0, step=1)
                fours = st.number_input("Fours", min_value=0, step=1)
                sixes = st.number_input("Sixes", min_value=0, step=1)
                wickets = st.number_input("Wickets", min_value=0, step=1)
                overs = st.number_input("Overs Bowled", min_value=0.0, step=0.1)
                conceded = st.number_input("Runs Conceded", min_value=0, step=1)

            else:
                goals = st.number_input("Goals", min_value=0, step=1)
                assists = st.number_input("Assists", min_value=0, step=1)
                shots = st.number_input("Shots", min_value=0, step=1)
                tackles = st.number_input("Tackles", min_value=0, step=1)
                passes = st.number_input("Passes Completed", min_value=0, step=1)
                minutes = st.number_input(
                    "Minutes Played", min_value=0, max_value=120, step=1
                )

            submitted = st.form_submit_button("Save Performance")

            if submitted:
                conn = sqlite3.connect(DB_PATH)

                if sport == "Cricket":
                    conn.execute("""
                        INSERT INTO cricket_batting
                        (player_id, runs, balls_faced, fours, sixes)
                        VALUES (?, ?, ?, ?, ?)
                    """, (player_id, runs, balls, fours, sixes))

                    conn.execute("""
                        INSERT INTO cricket_bowling
                        (player_id, overs, runs_conceded, wickets)
                        VALUES (?, ?, ?, ?)
                    """, (player_id, overs, conceded, wickets))

                else:
                    conn.execute("""
                        INSERT INTO football_performance
                        (player_id, goals, assists, shots, tackles,
                         passes_completed, minutes_played)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        player_id, goals, assists, shots,
                        tackles, passes, minutes
                    ))

                conn.commit()
                conn.close()

                st.success("Player performance saved successfully!")
                st.rerun()

    st.subheader("📊 Performance Records")

    if sport == "Cricket":
        records = get_data("""
            SELECT p.name, b.runs, b.balls_faced, b.fours,
                   b.sixes, w.wickets, w.overs
            FROM players p
            LEFT JOIN cricket_batting b ON p.id = b.player_id
            LEFT JOIN cricket_bowling w ON p.id = w.player_id
            WHERE p.sport = 'Cricket'
        """)
    else:
        records = get_data("""
            SELECT p.name, f.goals, f.assists, f.shots,
                   f.tackles, f.passes_completed, f.minutes_played
            FROM players p
            LEFT JOIN football_performance f ON p.id = f.player_id
            WHERE p.sport = 'Football'
        """)

    if records:
        st.dataframe(records, use_container_width=True)
    else:
        st.info("No performance records available.")
elif page == "Cricket Analytics":

    st.title("🏏 Cricket Analytics")
    st.caption("Cricket statistics and performance analysis.")

    batting = get_data("""
        SELECT p.name, SUM(b.runs), SUM(b.fours), SUM(b.sixes)
        FROM cricket_batting b
        JOIN players p ON p.id = b.player_id
        GROUP BY p.id, p.name
        ORDER BY SUM(b.runs) DESC
    """)

    bowling = get_data("""
        SELECT p.name, SUM(w.wickets), SUM(w.runs_conceded)
        FROM cricket_bowling w
        JOIN players p ON p.id = w.player_id
        GROUP BY p.id, p.name
        ORDER BY SUM(w.wickets) DESC
    """)

    total_runs = sum(row[1] or 0 for row in batting)
    total_wickets = sum(row[1] or 0 for row in bowling)

    col1, col2 = st.columns(2)
    col1.metric("Total Runs", total_runs)
    col2.metric("Total Wickets", total_wickets)

    st.subheader("🏆 Top Run Scorers")

    if batting:
        st.dataframe(
            batting,
            use_container_width=True,
            column_config={
                "name": "Player",
                "SUM(b.runs)": "Runs",
                "SUM(b.fours)": "Fours",
                "SUM(b.sixes)": "Sixes"
            }
        )
        st.bar_chart(
            {row[0]: row[1] or 0 for row in batting},
            x_label="Player",
            y_label="Runs"
        )
    else:
        st.info("No cricket batting records yet.")

    st.subheader("🎯 Top Wicket Takers")

    if bowling:
        st.dataframe(bowling, use_container_width=True)
        st.bar_chart(
            {row[0]: row[1] or 0 for row in bowling},
            x_label="Player",
            y_label="Wickets"
        )
    else:
        st.info("No cricket bowling records yet.")
elif page == "Football Analytics":

    st.title("⚽ Football Analytics")
    st.caption("Football statistics and player analysis.")

    goals = get_data("""
        SELECT p.name, SUM(f.goals), SUM(f.assists),
               SUM(f.shots), SUM(f.tackles)
        FROM football_performance f
        JOIN players p ON p.id = f.player_id
        GROUP BY p.id, p.name
        ORDER BY SUM(f.goals) DESC
    """)

    total_goals = sum(row[1] or 0 for row in goals)
    total_assists = sum(row[2] or 0 for row in goals)

    col1, col2 = st.columns(2)
    col1.metric("Total Goals", total_goals)
    col2.metric("Total Assists", total_assists)

    st.subheader("🏆 Player Statistics")

    if goals:
        st.dataframe(
            goals,
            use_container_width=True,
            column_config={
                "name": "Player",
                "SUM(f.goals)": "Goals",
                "SUM(f.assists)": "Assists",
                "SUM(f.shots)": "Shots",
                "SUM(f.tackles)": "Tackles"
            }
        )

        st.subheader("⚽ Top Goal Scorers")
        st.bar_chart(
            {row[0]: row[1] or 0 for row in goals},
            x_label="Player",
            y_label="Goals"
        )

        st.subheader("🎯 Assists Comparison")
        st.bar_chart(
            {row[0]: row[2] or 0 for row in goals},
            x_label="Player",
            y_label="Assists"
        )
    else:
        st.info("No football performance records available yet.")
elif page == "League Standings":

    st.title("🏆 League Standings")
    st.caption("Team rankings and tournament points table.")

    sport = st.selectbox(
        "Select Sport", ["Cricket", "Football"]
    )

    teams = get_data(
        "SELECT team_name FROM teams WHERE sport = ?",
        (sport,)
    )

    standings = []

    for team in teams:
        name = team[0]

        matches = get_data("""
            SELECT team_a, team_b, team_a_score, team_b_score,
                   winning_team, status
            FROM matches
            WHERE sport = ?
            AND (team_a = ? OR team_b = ?)
        """, (sport, name, name))

        played = 0
        wins = 0
        losses = 0
        draws = 0

        for match in matches:
            if match[5] != "Completed":
                continue

            played += 1

            if match[4] == name:
                wins += 1
            elif match[4] and match[4] != name:
                losses += 1
            else:
                draws += 1

        points = wins * 2 + draws

        standings.append({
            "Team": name,
            "Played": played,
            "Won": wins,
            "Lost": losses,
            "Draw": draws,
            "Points": points
        })

    standings.sort(
        key=lambda x: (x["Points"], x["Won"]),
        reverse=True
    )

    if standings:
        for index, team in enumerate(standings, start=1):
            team["Rank"] = index

        st.dataframe(
            standings,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("🥇 Team Points Chart")

        st.bar_chart(
            {team["Team"]: team["Points"] for team in standings},
            x_label="Team",
            y_label="Points"
        )
    else:
        st.info("No teams registered for this sport yet.")

    st.caption(
        "Points system: Win = 2 points, Draw = 1 point. "
        "Only matches marked Completed are counted."
    )
