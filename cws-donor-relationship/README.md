# CWS Donor Relationship Management Prototype

A working prototype built for the **Centre for Wildlife Studies (CWS)**, Bengaluru,
to answer one question:

> **Should CWS build, buy, or adapt a donor relationship management system?**

This is **not** a generic contact database. It demonstrates a specific workflow:
turning donor information that is currently scattered across Flodesk, Razorpay,
event lists, and spreadsheets into **one unified relationship history** per donor
or organisation, with a **human fundraiser** always in the loop for what happens next.

> ⚠️ **This is a prototype. Every donor, organisation, donation, and interaction
> in this application is fictional dummy data**, generated for demonstration
> purposes only. No real personal or donor data is included anywhere in this
> codebase.

---

## 1. Project overview

CWS's fundraisers currently have to piece together a donor's story by hand:
checking Flodesk for what emails were sent, Razorpay for what was actually paid,
a spreadsheet for event attendance, and their own memory for what was discussed
on the last call. This prototype shows what it looks like when all of that lives
in one place, organised around the donor rather than around the data source.

The core idea, visualised on the dashboard:

```
SCATTERED RECORDS → UNIFIED DONOR PROFILE → RELATIONSHIP TIMELINE
                   → CONTEXT → SUGGESTED NEXT STEP → HUMAN FUNDRAISER DECISION
```

The most important page in the application is **not the dashboard** — it's the
individual donor profile (`/donors/<id>`) and organisation profile
(`/organisations/<id>`), where a fundraiser can see everything CWS knows about
that relationship in one scroll.

**The system never contacts a donor automatically.** Every recommendation is a
suggestion, shown with its reasoning, that a fundraiser must explicitly Review,
Dismiss, or Mark Complete.

---

## 2. Features

- **Individual donor & organisation directories** with search and server-side
  filtering (status, acquisition source, interest, organisation type) — no
  JavaScript, just GET query parameters.
- **Unified donor/organisation profiles**: about, relationship info, interests,
  donations, campaign engagement, event attendance, communications,
  interactions/meetings, and a chronological relationship timeline, all in one
  view.
- **Reusable relationship timeline** component merging every record type
  (acquisition, donations, campaign engagement, events, communications,
  interactions) into a single sorted history.
- **Explainable, rule-based recommendation engine** — every suggested action
  ships with the reason behind it (e.g. *"Donor has repeatedly engaged with
  elephant conservation content and made a recent donation..."*).
- **Follow-ups view** — Due Today / Upcoming / Overdue / Completed, with
  one-click Complete/Dismiss actions (plain HTML forms).
- **Campaigns and Events** views showing engagement stats, attribution, and
  attendee lists.
- **AI Fundraising Assistant** (`/assistant`) — ask natural-language questions
  like *"Summarise Ananya Sharma's relationship with CWS"* or *"What follow-ups
  are due?"*, answered by a deterministic rule-based engine today, architected
  so a real LLM can be swapped in later.
- **AI Call Notes** (`/assistant/call-notes`) — paste free-text call notes,
  extract contact/interest/request/follow-up date, review the extraction, and
  save it as a logged interaction with one click.
- **No JavaScript anywhere.** Every interaction is a normal HTML form posting
  to a Flask route, which updates the database and redirects/renders a template.

---

## 3. Architecture

```
Browser (HTML forms only)
        │  GET / POST
        ▼
Flask routes (app/routes/*.py)
        │  calls
        ▼
Services (app/services/*.py)
   ├─ donor_service.py          → search/filter queries
   ├─ timeline_service.py       → merges records into one timeline
   ├─ recommendation_service.py → explainable rule-based suggestions
   └─ ai_service.py             → assistant Q&A + call notes extraction
        │  reads/writes
        ▼
SQLAlchemy models (app/models/*.py)
        │
        ▼
SQLite (instance/cws.db)
```

Templates are rendered server-side with Jinja2 (`app/templates/`); styling is
plain CSS with design tokens in `app/static/css/style.css` plus page-specific
stylesheets (`dashboard.css`, `donor.css`, `responsive.css`).

### Why this structure matters for the build/buy/adapt question

The **services layer** is deliberately separated from routes so that:
- the recommendation logic (`recommendation_service.py`) could be swapped for a
  more sophisticated model without touching a single route or template,
- the AI layer (`ai_service.py`) is the *only* file that would need to change
  to connect a real LLM,
- and the timeline/donor-service logic could, in an "adapt" scenario, be
  re-pointed at an existing CRM's API instead of the local database with
  minimal disruption to the rest of the app.

---

## 4. Database schema

All tables live in `instance/cws.db` (SQLite), created automatically on first
run. Key tables:

| Table | Purpose |
|---|---|
| `individual_donor` | People who give directly |
| `organisation` | Foundations, trusts, CSR partners, institutions |
| `organisation_contact` | People at an organisation |
| `interest` / `donor_interest` | Conservation interest areas (many-to-many) |
| `donation` | A single gift, linked to a donor **or** an organisation |
| `campaign` / `campaign_engagement` | Fundraising campaigns and donor engagement with them |
| `event` / `event_attendance` | CWS events and who attended |
| `communication` | Sent/received emails, newsletters, SMS, WhatsApp |
| `interaction` | Calls, meetings, and other human touchpoints, with next steps |
| `grant` | Organisation grants, with reporting/proposal deadlines |
| `suggested_action` | Persisted fundraiser decisions on suggestions (Reviewed/Dismissed/Completed) |

Full column-level detail is in `app/models/*.py` — each model is intentionally
kept close to the field list in the original project brief.

---

## 5. Installation

### Requirements
- Python 3.9+

### Steps

```bash
# 1. Clone or unzip the project, then move into it
cd cws-donor-relationship

# 2. Create a virtual environment
python -m venv venv

# 3. Activate it
#    Windows:
venv\Scripts\activate
#    macOS / Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. (Optional) copy the environment template
cp .env.example .env

# 6. Run the app
python run.py
```

Then open **http://127.0.0.1:5000** in your browser.

## 6. Virtual environment setup

See step 2–3 above. A virtual environment keeps this project's Flask/SQLAlchemy
versions isolated from anything else on your machine. `venv/` is already listed
in `.gitignore`.

## 7. Dependencies

Declared in `requirements.txt`:

```
Flask==3.0.3
Flask-SQLAlchemy==3.1.1
Flask-WTF==1.2.1
python-dotenv==1.0.1
Werkzeug==3.0.3
```

## 8. Database initialisation

No manual step is required. `run.py` calls `db.create_all()` inside an app
context every time the app starts, which creates any missing tables in
`instance/cws.db`.

## 9. Sample data generation

Also automatic. `run.py` calls `run_seed_if_needed()`
(`app/utils/seed_data.py`), which checks whether any individual donors already
exist — if the database is empty, it generates the full set of dummy sample
data (donors, organisations, campaigns, events, donations, grants,
communications, interactions, and suggested actions) using a fixed random seed
so the data is reproducible. If you ever want a completely fresh dataset,
delete `instance/cws.db` and restart the app.

## 10. How to run

```bash
python run.py
```

This starts the Flask development server on `http://127.0.0.1:5000` with
debug mode on. **Do not use this server in production** — see section 14 for
notes on a production deployment path.

---

## 11. Project routes

| Route | Purpose |
|---|---|
| `GET /` | Dashboard |
| `GET /donors/` | Individual donor directory (search + filters) |
| `GET/POST /donors/new` | Add individual donor |
| `GET /donors/<id>` | **Donor profile** — the core page |
| `GET/POST /donors/<id>/edit` | Edit donor |
| `POST /donors/<id>/suggestions/<review\|dismiss\|complete>` | Act on a suggested next step |
| `GET /organisations/` | Organisation directory (search + filters) |
| `GET/POST /organisations/new` | Add organisation |
| `GET /organisations/<id>` | **Organisation profile** |
| `GET/POST /organisations/<id>/edit` | Edit organisation |
| `POST /organisations/<id>/suggestions/<review\|dismiss\|complete>` | Act on a suggested next step |
| `GET/POST /interactions/new` | Log a call/meeting/email/etc. |
| `GET /interactions/<id>` | Interaction detail |
| `GET /follow-ups/` | Due Today / Upcoming / Overdue / Completed |
| `POST /follow-ups/<id>/complete` | Mark a follow-up complete |
| `POST /follow-ups/<id>/dismiss` | Dismiss a follow-up |
| `GET /campaigns/` | Campaign list |
| `GET /campaigns/<id>` | Campaign detail (engagement + attributed donations) |
| `GET /events/` | Event list |
| `GET /events/<id>` | Event detail (attendee list) |
| `GET /assistant/` | AI Fundraising Assistant |
| `POST /assistant/ask` | Ask the assistant a question |
| `GET /assistant/call-notes` | AI Call Notes tool |
| `POST /assistant/call-notes/analyse` | Extract structured info from notes |
| `POST /assistant/call-notes/save` | Save extracted notes as an interaction |

---

## 12. AI architecture

Both AI-facing features (the Fundraising Assistant and Call Notes extraction)
are implemented in **`app/services/ai_service.py`** using deterministic,
rule-based logic — pattern matching on donor/organisation names, interest
keywords, and simple regular expressions for names, requests, and dates. This
means the prototype runs **with zero external dependencies, no API keys, and
no internet connection required.**

The module is intentionally structured so a real LLM (for example, the Claude
API) could be substituted later **without changing any route or template**:

```python
# app/services/ai_service.py

def answer_question(question):
    # Today: rule-based matching against donor/org records.
    # Future: build a prompt from the same donor/org context this
    # function already gathers, and call a real model instead:
    #
    #   context = summarise_donor(donor) or org summary
    #   prompt = f"{context}\n\nFundraiser question: {question}"
    #   return _call_llm(prompt)
    ...
```

`config.py` already exposes `AI_PROVIDER`, `AI_API_KEY`, and `AI_MODEL` (via
environment variables — see `.env.example`) for exactly this purpose. Routes
in `app/routes/assistant.py` only ever call `ai_service.answer_question(...)`
and `ai_service.extract_call_notes(...)`, so the swap is isolated to one file.

---

## 13. Build vs Buy vs Adapt context

This prototype exists to help answer CWS's real question, not to be the final
system. A few observations from building it:

**What favours "Adapt" (an existing CRM, customised):**
- Donations, contacts, and campaign tracking are well-trodden ground —
  platforms like Salesforce Nonprofit Cloud, Bloomerang, or Keela already
  handle payment gateway integrations (e.g. Razorpay), email tool sync (e.g.
  Flodesk), and reporting out of the box.
- CWS's team is small; ongoing maintenance of custom software has a real cost
  that a hosted platform avoids.

**What favours "Build" (a custom system like this prototype):**
- CWS's actual pain point isn't storage — it's **synthesis**: knowing at a
  glance what a donor cares about, what's already been said to them, and what
  a fundraiser should do next. Most off-the-shelf CRMs show *lists of records*,
  not a *narrative relationship history* — this prototype's donor profile and
  timeline are purpose-built to solve exactly that.
- The explainable recommendation engine (`recommendation_service.py`) reflects
  CWS-specific judgement (e.g. "reporting deadline approaching" for grants,
  "repeated engagement without contact" for individuals) that a generic CRM's
  built-in automation would not replicate without significant configuration —
  and even then, usually as an opaque black box rather than transparent rules.

**A likely "Buy + Adapt" middle path:**
- Use a mainstream CRM for the parts that are genuinely commodity (payment
  reconciliation, email deliverability, contact storage), and invest custom
  engineering only in the relationship-synthesis layer this prototype
  demonstrates — the unified timeline and the explainable next-step engine —
  either as a thin layer on top of the CRM's API or a lightweight internal
  tool fundraisers check alongside it.

This prototype's clean separation between **data models**, **services**, and
**presentation** means whichever direction CWS chooses, the
`recommendation_service.py` and `timeline_service.py` logic could be
re-pointed at a purchased CRM's data instead of this local SQLite database
with comparatively little rework.

---

## 14. Future integration possibilities

- **Real payment data**: replace the Razorpay-flavoured dummy `Donation`
  records with an actual Razorpay webhook/API integration.
- **Real email data**: sync `Communication` records from Flodesk's API instead
  of seeded dummy data.
- **Real AI model**: connect `ai_service.py` to the Claude API (or another
  provider) using the `AI_PROVIDER` / `AI_API_KEY` / `AI_MODEL` config already
  in place, to move from rule-based to model-based assistant responses and
  call-note extraction.
- **Authentication**: add fundraiser accounts (e.g. Flask-Login) so
  "Reviewed/Dismissed/Completed" actions on suggestions are attributed to a
  specific person.
- **Production deployment**: swap the Flask dev server for a WSGI server
  (gunicorn/uWSGI) behind a reverse proxy, and move from SQLite to PostgreSQL
  for concurrent multi-user access.
- **CSV/spreadsheet import**: a bulk-import route to bring in the "scattered
  spreadsheets" CWS currently relies on, mapped into the unified schema here.

---

## Project structure

```
cws-donor-relationship/
├── run.py                  # Entry point — creates tables, seeds data, runs server
├── config.py                # App configuration (reads .env)
├── requirements.txt
├── .env.example
├── .gitignore
├── app/
│   ├── __init__.py          # App factory, blueprint registration
│   ├── extensions.py        # db, csrf
│   ├── models/               # SQLAlchemy models
│   ├── routes/                # Flask blueprints (one per feature area)
│   ├── services/               # Business logic: timeline, recommendations, AI, search/filter
│   ├── utils/                   # seed_data.py, helpers.py (Jinja filters)
│   ├── templates/                # Jinja2 templates, organised by feature
│   └── static/css/                # style.css (design tokens), dashboard.css, donor.css, responsive.css
└── instance/
    └── cws.db                  # Created automatically on first run
```
