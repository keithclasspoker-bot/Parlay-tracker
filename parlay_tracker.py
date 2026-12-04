import streamlit as st
import requests
import time
import pandas as pd

st.set_page_config(page_title="Live Parlay Tracker", page_icon="🏈", layout="wide")
st.title("🏈 Live NFL Parlay Tracker")

PARLAY = [
{"player": "Patrick Mahomes", "stat": "passing_yards", "threshold": 250, "label": "Mahomes 250+ Pass Yards"},
{"player": "Josh Downs", "stat": "receiving_yards", "threshold": 50, "label": "Josh Downs 50+ Rec Yards"},
{"player": "Travis Kelce", "stat": "receptions", "threshold": 3.5, "label": "Kelce Over 3.5 Receptions"},
{"team": "Kansas City Chiefs", "stat": "spread", "threshold": 4, "label": "Chiefs +4"}
]

def get_scoreboard():
url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
return requests.get(url, timeout=10).json()

def get_game_summary(event_id):
url = f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event={event_id}"
return requests.get(url, timeout=10).json()

def find_live_game():
data = get_scoreboard()
for event in data.get("events", []):
if "Chiefs" in event["name"]:
if event["status"]["type"]["name"] in ["STATUS_IN_PROGRESS", "STATUS_HALFTIME"]:
return event
return None

game = find_live_game()

if not game:
st.warning("No live Chiefs game found.")
st.stop()

summary = get_game_summary(game["id"])
st.subheader(f"{game['name']} — {game['status']['type']['detail']}")

# Get scores
scores = {}
for c in summary["header"]["competitions"][0]["competitors"]:
scores[c["team"]["displayName"]] = int(c["score"])

cols = st.columns(2)
for i, (team, pts) in enumerate(scores.items()):
cols[i].metric(team, pts)

st.markdown("---")
st.subheader("Parlay Status")
st.info("This is a simplified version. Full player stats parsing is still being refined.")

st.write("Current Score Margin (Chiefs):", scores.get("Kansas City Chiefs", 0) - scores.get("Los Angeles Rams", 0))

st.success("App is running! We can improve the player stats next.")

