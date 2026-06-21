# Client Query Management System

A Streamlit + SQL project to organize, track, and close client support
queries — built from the GUVI/HCL "Client Query Management System" capstone
brief.

## 🧩 Tech Stack
- **Python** – application logic
- **SQLite** (default, zero-setup) or **MySQL** (swap a flag in `db.py`)
- **Streamlit** – web dashboard
- **Pandas** – data cleaning + loading
- **hashlib (SHA-256)** – password hashing

## 📁 Project Files
| File | Purpose |
|---|---|
| `db.py` | DB connection helper (SQLite by default, MySQL optional) |
| `init_db.py` | Creates `users` and `queries` tables |
| `auth.py` | Password hashing + login/register logic |
| `load_data.py` | Cleans `synthetic_client_queries.csv` and loads it into `queries` |
| `app.py` | The Streamlit app (Login, Client page, Support dashboard) |
| `synthetic_client_queries.csv` | The provided dataset |

## 🚀 Step-by-Step: How to Run

1. **Install dependencies**
   ```bash
   pip install pandas streamlit altair
   # only if you switch to MySQL:
   pip install mysql-connector-python
   ```

2. **Create the database tables**
   ```bash
   python init_db.py
   ```
   This creates `cqms.db` (SQLite file) with two tables: `users` and `queries`.

3. **Load the dataset**
   ```bash
   python load_data.py
   ```
   This reads `synthetic_client_queries.csv`, cleans it (drops duplicates,
   fixes blank rows, normalizes the `status` column from `Opened/Closed` →
   `Open/Closed`), and inserts ~5,200 rows into the `queries` table.

4. **Run the app**
   ```bash
   streamlit run app.py
   ```
   Opens at `http://localhost:8501`.

5. **Using the app**
   - Go to the **Register** tab, create a `Client` account and a `Support`
     account (e.g. username `client1` / `support1`).
   - Log in as **Client** → submit a new query (email, mobile, heading,
     description). It's saved with `status = Open` and a timestamp.
   - Log out, log in as **Support** → see KPIs (Total/Open/Closed/Avg
     resolution time), filter queries by status/category, close an open
     query (auto-stamps `query_closed_time`), and view a bar chart of
     query volume by category.

## 🗄️ Database Schema

**users**
| column | type |
|---|---|
| username | TEXT, unique |
| hashed_password | TEXT (SHA-256) |
| role | TEXT ('Client' / 'Support') |

**queries**
| column | type |
|---|---|
| query_id | TEXT, primary key |
| client_email | TEXT |
| client_mobile | TEXT |
| query_heading | TEXT |
| query_description | TEXT |
| status | TEXT ('Open' / 'Closed') |
| query_created_time | TEXT (timestamp) |
| query_closed_time | TEXT (timestamp, NULL until closed) |

## 🔁 Switching to MySQL
Open `db.py`, set `USE_MYSQL = True`, fill in `MYSQL_CONFIG` with your host /
user / password / database name, then create an empty database in MySQL
(`CREATE DATABASE cqms;`) before running `init_db.py` again.

## 📊 Metrics the dashboard shows
- Total / Open / Closed query counts
- Average resolution time (hours) for closed queries
- Query volume by category (bar chart) — helps spot support backlogs

## 📚 Reference Links from the Project Brief
- Project Live Evaluation booking: https://forms.gle/1m2Gsro41fLtZurRA
  (opens Saturday after 2 PM and Sundays; DS/AIML slot 5:30–7:00 PM,
  BADM/DE slot 11:30 AM–1:00 PM, Mon–Sat)
- Project Doubt Clarification Session: Mon–Sat, 3:30–4:30 PM (book before
  12:00 PM same day) — link is a Google Doc embedded in the original PDF
  ("PDS"), open it directly from the PDF you uploaded since it's a private
  shortcut link tied to your GUVI account.
- EDA Guide, Capstone Explanation Guideline, GitHub Reference, Streamlit
  Reference, and Orientation videos are all linked as embedded Google
  Drive/Doc files inside the original PDF (pages 7–8) — these are
  account-restricted GUVI LMS links, so please open them directly from your
  uploaded PDF or LMS portal; I can't fetch their content from here.

## ✅ Next Steps for Submission
1. Push this folder to a public GitHub repo (`git init`, `git add .`,
   `git commit -m "Client Query Management System"`, `git push`).
2. Make sure this README is your repo's `README.md`.
3. Book your Live Evaluation slot using the link above.
