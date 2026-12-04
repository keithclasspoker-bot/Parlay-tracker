import streamlit as st
import requests
import time
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Live Parlay Tracker", page_icon="🏈", layout="wide")

st.title("🏈 Live NFL Parlay Tracker")
st.caption("Real-time SGP monitoring")

PARLAY = [
{
"player": "Patrick Mahomes",
"stat": "passing_yards",
"threshold": 250,
"direction": "over",
"label": "Mahomes 250+ Pass Yards"
},
{
"player": "Josh Downs",
"stat": "receiving_yards",
"threshold": 50,
"direction": "over",
"label": "Josh Downs 50+ Rec Yards"
},
{
"player": "Travis Kelce",
"stat": "receptions",
"threshold": 3.5,
"direction": "over",
"label": "Kelce Over 3.5 Receptions"
},
{
"team": "Kansas City Chiefs",
"stat": "spread",
"threshold": 4,
"direction": "cover",
"label": "Chiefs +4"
}
]

def get_scoreboard():
url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
r = requests.get(url, timeout=10)
return r.json()

def get_game_summary(event_id):
url = f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event={event_id}"
r = requests.get(url, timeout=10)
return r.json()

def find_live_game(team_name="Chiefs"):
data = get_scoreboard()
for event in data.get("events", []):
if team_name.lower() in event["name"].lower():
status = event["status"]["type"]["name"]
if status in ["STATUS_IN_PROGRESS", "STATUS_HALFTIME"]:
return event
return None

def extract_player_stats(summary):
stats = {}
boxscore = summary.get("boxscore", {})
players = boxscore.get("players", [])

for team in players:
for category in team.get("statistics", []):
cat_name = category.get("name", "").lower()
keys = category.get("keys", [])
for athlete in category.get("athletes", []):
name = athlete["athlete"]["displayName"]
if name not in stats:
stats[name] = {}
values = athlete.get("stats", [])
for k, v in zip(keys, values):
try:
val = int(v)
except:
val = 0
if k == "YDS" and "


On Thu, Dec 3, 2026 at 6:54 PM Keith Wagner <keithclasspoker@gmail.com> wrote:
import streamlit as st
import requests
import time
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Live Parlay Tracker", page_icon="🏈", layout="wide")

st.title("🏈 Live NFL Parlay Tracker")
st.caption("Real-time SGP monitoring")

PARLAY = [
{
"player": "Patrick Mahomes",
"stat": "passing_yards",
"threshold": 250,
"direction": "over",
"label": "Mahomes 250+ Pass Yards"
},
{
"player": "Josh Downs",
"stat": "receiving_yards",
"threshold": 50,
"direction": "over",
"label": "Josh Downs 50+ Rec Yards"
},
{
"player": "Travis Kelce",
"stat": "receptions",
"threshold": 3.5,
"direction": "over",
"label": "Kelce Over 3.5 Receptions"
},
{
"team": "Kansas City Chiefs",
"stat": "spread",
"threshold": 4,
"direction": "cover",
"label": "Chiefs +4"
}
]

def get_scoreboard():
url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
r = requests.get(url, timeout=10)
return r.json()

def get_game_summary(event_id):
url = f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event={event_id}"
r = requests.get(url, timeout=10)
return r.json()

def find_live_game(team_name="Chiefs"):
data = get_scoreboard()
for event in data.get("events", []):
if team_name.lower() in event["name"].lower():
status = event["status"]["type"]["name"]
if status in ["STATUS_IN_PROGRESS", "STATUS_HALFTIME"]:
return event
return None

def extract_player_stats(summary):
stats = {}
boxscore = summary.get("boxscore", {})
players = boxscore.get("players", [])

for team in players:
for category in team.get("statistics", []):
cat_name = category.get("name", "").lower()
keys = category.get("keys", [])
for athlete in category.get("athletes", []):
name = athlete["athlete"]["displayName"]
if name not in stats:
stats[name] = {}
values = athlete.get("stats", [])
for k, v in zip(keys, values):
try:
val = int(v)
except:
val = 0
if k == "YDS" and "pass" in cat_name:
stats[name]["passing_yards"] = val
elif k == "YDS" and "receiv" in cat_name:
stats[name]["receiving_yards"] = val
elif k == "REC":
stats[name]["receptions"] = val
return stats

def get_score(summary):
competitors = summary["header"]["competitions"][0]["competitors"]
score = {}
for c in competitors:
score[c["team"]["displayName"]] = int(c["score"])
return score

refresh = st.sidebar.slider("Auto-refresh (seconds)", 15, 60, 20)

game = find_live_game("Chiefs")

if not game:
st.warning("No live Chiefs game found right now.")
st.stop()

event_id = game["id"]
summary = get_game_summary(event_id)
status = game["status"]["type"]["detail"]

st.subheader(f"{game['name']} — {status}")

scores = get_score(summary)
cols = st.columns(len(scores))
for i, (team, pts) in enumerate(scores.items()):
cols[i].metric(team, pts)

player_stats = extract_player_stats(summary)

st.markdown("---")
st.subheader("Parlay Status")

results = []
all_hit = True

for leg in PARLAY:
current = 0
status_text = "🔄 Pending"
progress = 0.0

if leg["stat"] == "spread":
chiefs = scores.get("Kansas City Chiefs", 0)
rams = scores.get("Los Angeles Rams", 0)
margin = chiefs - rams
if margin + leg["threshold"] > 0:
status_text = "✅ Covering"
progress = 1.0
elif margin + leg["threshold"] == 0:
status_text = "➖ Push"
progress = 0.5
else:
status_text = "❌ Not covering"
all_hit = False
current = margin
else:
current = player_stats.get(leg["player"], {}).get(leg["stat"], 0)
if leg["direction"] == "over":
if current > leg["threshold"]:
status_text = "✅ HIT"
progress = 1.0
else:
progress = min(current / leg["threshold"], 0.99)
status_text = f"🔄 {current} / {leg['threshold']}"
all_hit = False

results.append({
"Leg": leg["label"],
"Current": current,
"Needed": leg["threshold"],
"Status": status_text,
"Progress": progress
})

df = pd.DataFrame(results)
st.dataframe(df[["Leg", "Current", "Needed", "Status"]], use_container_width=True, hide_index=True)

for r in results:
st.write(r["Leg"])
st.progress(r["Progress"])

st.markdown("---")
if all_hit:
st.success("🔥 ENTIRE PARLAY IS CURRENTLY HITTING!")
else:
st.info("Parlay still live — some legs pending")

with st.expander("Raw Player Stats"):
st.json(player_stats)

time.sleep(refresh)
st.rerun()

On Thu, Dec 3, 2026 at 6:51 PM Keith Wagner <keithclasspoker@gmail.com> wrote:
import streamlit as st
import requests
import time
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Live Parlay Tracker", page_icon="🏈", layout="wide")

st.title("🏈 Live NFL Parlay Tracker")
st.caption("Real-time SGP monitoring")

PARLAY = [
{
"player": "Patrick Mahomes",
"stat": "passing_yards",
"threshold": 250,
"direction": "over",
"label": "Mahomes 250+ Pass Yards"
},
{
"player": "Josh Downs",
"stat": "receiving_yards",
"threshold": 50,
"direction": "over",
"label": "Josh Downs 50+ Rec Yards"
},
{
"player": "Travis Kelce",
"stat": "receptions",
"threshold": 3.5,
"direction": "over",
"label": "Kelce Over 3.5 Receptions"
},
{
"team": "Kansas City Chiefs",
"stat": "spread",
"threshold": 4,
"direction": "cover",
"label": "Chiefs +4"
}
]

def get_scoreboard():
url = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"
r = requests.get(url, timeout=10)
return r.json()

def get_game_summary(event_id):
url = f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event={event_id}"
r = requests.get(url, timeout=10)
return r.json()

def find_live_game(team_name="Chiefs"):
data = get_scoreboard()
for event in data.get("events", []):
if team_name.lower() in event["name"].lower():
status = event["status"]["type"]["name"]
if status in ["STATUS_IN_PROGRESS", "STATUS_HALFTIME"]:
return event
return None

def extract_player_stats(summary):
stats = {}
boxscore = summary.get("boxscore", {})
players = boxscore.get("players", [])

for team in players:
for category in team.get("statistics", []):
cat_name = category.get("name", "").lower()
keys = category.get("keys", [])
for athlete in category.get("athletes", []):
name = athlete["athlete"]["displayName"]
if name not in stats:
stats[name] = {}
values = athlete.get("stats", [])
for k, v in zip(keys, values):
try:
val = int(v)
except:
val = 0
if k == "YDS" and "pass" in cat_name:
stats[name]["passing_yards"] = val
elif k == "YDS" and "receiv" in cat_name:
stats[name]["receiving_yards"] = val
elif k == "REC":
stats[name]["receptions"] = val
return stats

def get_score(summary):
competitors = summary["header"]["competitions"][0]["competitors"]
score = {}
for c in competitors:
score[c["team"]["displayName"]] = int(c["score"])
return score

refresh = st.sidebar.slider("Auto-refresh (seconds)", 15, 60, 20)

game = find_live_game("Chiefs")

if not game:
st.warning("No live Chiefs game found right now.")
st.stop()

event_id = game["id"]
summary = get_game_summary(event_id)
status = game["status"]["type"]["detail"]

st.subheader(f"{game['name']} — {status}")

scores = get_score(summary)
cols = st.columns(len(scores))
for i, (team, pts) in enumerate(scores.items()):
cols[i].metric(team, pts)

player_stats = extract_player_stats(summary)

st.markdown("---")
st.subheader("Parlay Status")

results = []
all_hit = True

for leg in PARLAY:
current = 0
status_text = "🔄 Pending"
progress = 0.0

if leg["stat"] == "spread":
chiefs = scores.get("Kansas City Chiefs", 0)
rams = scores.get("Los Angeles Rams", 0)
margin = chiefs - rams
if margin + leg["threshold"] > 0:
status_text = "✅ Covering"
progress = 1.0
elif margin + leg["threshold"] == 0:
status_text = "➖ Push"
progress = 0.5
else:
status_text = "❌ Not covering"
all_hit = False
current = margin
else:
current = player_stats.get(leg["player"], {}).get(leg["stat"], 0)
if leg["direction"] == "over":
if current > leg["threshold"]:
status_text = "✅ HIT"
progress = 1.0
else:
progress = min(current / leg["threshold"], 0.99)
status_text = f"🔄 {current} / {leg['threshold']}"
all_hit = False

results.append({
"Leg": leg["label"],
"Current": current,
"Needed": leg["threshold"],
"Status": status_text,
"Progress": progress
})

df = pd.DataFrame(results)
st.dataframe(df[["Leg", "Current", "Needed", "Status"]], use_container_width=True, hide_index=True)

for r in results:
st.write(r["Leg"])
st.progress(r["Progress"])

st.markdown("---")
if all_hit:
st.success("🔥 ENTIRE PARLAY IS CURRENTLY HITTING!")
else:
st.info("Parlay still live — some legs pending")

with st.expander("Raw Player Stats"):
st.json(player_stats)

time.sleep(refresh)
st.rerun()
