<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo-dark.png">
    <img src="static/images/logo.png" alt="A Lap Ahead logo" width="380">
  </picture>
</p>

<p align="center"><strong>A simple, social Formula 1 prediction game.</strong><br>Predict each race weekend, score points when the results come in, and compete with friends in leagues.</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white" alt="Django">
  <img src="https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/APScheduler-background%20jobs-555">
</p>

<p align="center"><img src="docs/home-design.jpg" alt="A Lap Ahead home page" width="900"></p>

Built with Python and Django, from user interviews to a working web app (09/2025 to 02/2026).

---

## Why I built it

F1's fanbase has grown quickly, but the main game for fans, F1 Fantasy, asks a lot of them: budgets, power-ups, unclear rules, and results that arrive days later. I built A Lap Ahead with a UX designer and longtime F1 fan as my client, and her brief was simple: *let me make specific predictions about a race, score points, and compete with friends, without the complexity.*

Before writing any code I:

- **Interviewed my client** repeatedly, and kept her in the loop throughout the build.
- **Compared three existing games** (F1 Fantasy, GridRival and Superbru) to see where they lose players.
- **Ran a survey with 60 responses**, mostly from an F1 fan community on Reddit. Most fans preferred a simple prediction game over an in-depth one, and their complaints about existing games matched my client's: too much time and mental energy, unclear rules, and no quick results.

## What it does

- **Race predictions:** pick the top 15 finishers, the top 5 in qualifying, Driver of the Day, fastest lap and fastest pit stop time. You can change your picks until the race starts.
- **Automatic scoring** once official results are published, with **double points** for predictions made before qualifying.
- **Leagues:** every player joins a global, a national and a team league automatically. Players can also create private, password-protected leagues with a chat, an admin panel, and past standings and predictions for every race.
- **Driver collection:** points earn PitCoins, which buy packs of 150 past and present F1 drivers.
- **Telemetry and schedule:** race-by-race position charts and the full season calendar.
- **News feed** on the home page and **email reminders** on the Thursday before each race weekend.
- **Accounts** with sign-up, login, password reset by email, and sessions that keep you signed in.

## Screenshots

<table>
  <tr>
    <td width="50%"><img src="docs/predictions.jpg" alt="Making predictions"><br><sub><b>Making predictions:</b> top 15, Driver of the Day, fastest lap and pit stop time.</sub></td>
    <td width="50%"><img src="docs/results.jpg" alt="Results and points"><br><sub><b>Results:</b> your picks next to the real qualifying and race results, with points for each.</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/schedule.jpg" alt="Season schedule"><br><sub><b>Season schedule:</b> every race, with results and predictions for completed rounds.</sub></td>
    <td width="50%"><img src="docs/league-page.png" alt="Private league"><br><sub><b>Private league:</b> leaderboard, race-by-race history, chat and the admin panel.</sub></td>
  </tr>
</table>

## Scoring

| Prediction | Points |
|---|---|
| Race position exactly right | 2 |
| Race position one place off | 1 |
| Each correct pick in the qualifying top 5 | 1 |
| Driver of the Day | 4 |
| Fastest lap | 5 |
| Fastest pit stop | 1, 2, 4 or 8 for 2, 3, 4 or 5 correct significant figures |

Everything is doubled if the prediction was submitted before qualifying.

## How it works

**Choosing the data source.** I prototyped with three F1 data sources: F1DB (a downloadable SQLite database), FastF1 (a Python library) and OpenF1 (a live API). OpenF1 was the only option with real-time data, so it was meant to power live in-race predictions. Testing showed it was awkward to query and would not be sustainable or affordable at the scale I needed, so after discussing it with my client we dropped in-race predictions and built on F1DB. Points now update after each race rather than during it.

**Two databases, one ORM.** The app's own data (users, leagues, memberships, predictions, leaderboard history, chat) lives in an ER-modelled SQLite schema. F1 race data lives in a second database from [F1DB](https://github.com/f1db/f1db). Django's multi-database support lets both be queried through the same ORM, including cross-table queries between them.

**Keeping data current.** A background job (APScheduler) checks the F1DB GitHub releases API every 15 minutes. It downloads and swaps in the new database only when a new version is published, which then triggers scoring. A second job sends race-weekend reminder emails.

**Scoring engine.** [`schedule/scoring.py`](schedule/scoring.py) compares each prediction with the official results for the race, qualifying, Driver of the Day, fastest lap and pit stop, and applies the bonus multiplier.

**Driver images.** A script used the Google Search API to find a portrait for each of the 150 drivers. The results were inconsistent, so I checked every image by hand and replaced the wrong ones.

## Testing

I ran **46 end-to-end tests** covering navigation, authentication, predictions, scoring, leagues, the shop and email reminders. Because the season had ended by testing time, I reset the database and replayed the previous season race by race, with test accounts making predictions and joining leagues, to check that points were calculated correctly.

Two tests failed, and I fixed both:

- Unknown URLs showed a raw error instead of a proper 404 page.
- A user could open a private league's page by pasting its link, even if they weren't a member. The league page now checks membership and redirects.

## What I'd build next

- **Live league chat** using WebSockets, plus notifications for new messages.
- **A ban list for league admins**, since a kicked player can currently rejoin with the league code.
- **Automatic updates to the driver packs** when a new driver passes 20 career points.
- **An AI prediction bot** that competes in leagues using historical race data.
- **Friends, trading and driver rarities**, and a mobile app with notifications.

## Tech

Python, Django, SQLite, Django ORM, APScheduler, REST APIs, HTML and CSS.

## Running it locally

```bash
python -m venv venv
venv\Scripts\activate        # on macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
SECRET_KEY=any-long-random-string
EMAIL_HOST_USER=your-gmail-address
EMAIL_HOST_PASSWORD=your-gmail-app-password
```

Download `f1db-sqlite.zip` from the [F1DB releases](https://github.com/f1db/f1db/releases), extract `f1db.db` into the project root, then:

```bash
python manage.py migrate
python manage.py runserver
```

`schedule/schedulefunction.py` uses absolute Windows paths for the F1 database, so update those if you run it on another machine.
