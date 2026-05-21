# NagarikSeva v2 — Smart Governance Portal
### Full-Stack: Flask + SQLite + Vanilla JS Frontend

---

## 🚀 HOW TO RUN (3 steps)

```bash
# 1. Go into the project folder
cd nagarikseva-v2

# 2. Install Flask (Python must be installed)
pip install flask

# 3. Start the server
python server/app.py
```

Then open your browser at: **http://localhost:5000**

That's it. The SQLite database is auto-created on first run.

---

## 📁 Project Structure

```
nagarikseva-v2/
├── server/
│   ├── app.py              ← Flask backend (API + DB)
│   └── nagarikseva.db      ← SQLite database (auto-created)
├── public/
│   ├── index.html          ← Homepage
│   ├── services.html       ← Problem 1: Citizen Services
│   ├── grievance.html      ← Problem 2: AI Grievance System
│   ├── opendata.html       ← Problem 3: Open Data Portal
│   ├── dashboard.html      ← Analytics Dashboard
│   ├── css/
│   │   └── style.css       ← Shared design system
│   └── js/
│       ├── common.js       ← API client, toast, utilities
│       └── nav.js          ← Shared navbar + footer
└── README.md
```

---

## 🏛️ Problem Statements Covered

| # | Problem | Page | Backend Endpoint |
|---|---------|------|-----------------|
| 1 | Digital service delivery | `services.html` | `POST /api/applications`, `GET /api/applications/:ref` |
| 2 | AI grievance redressal | `grievance.html` | `POST /api/grievances`, `POST /api/ai/route` |
| 3 | Open data transparency | `opendata.html` | `GET /api/datasets`, `POST /api/datasets/:id/download` |
| + | Admin dashboard | `dashboard.html` | `GET /api/dashboard` |

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /api/applications | Submit new service application |
| GET  | /api/applications | List all applications (filterable) |
| GET  | /api/applications/:ref | Track specific application |
| POST | /api/grievances | File a complaint (auto AI-routed) |
| GET  | /api/grievances | List grievances (searchable) |
| GET  | /api/grievances/:ticket | Get specific grievance |
| POST | /api/tax | Record tax payment |
| GET  | /api/datasets | List all open datasets |
| POST | /api/datasets/:id/download | Increment download counter |
| POST | /api/ai/route | AI department routing preview |
| GET  | /api/dashboard | Full stats for dashboard |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3 + Flask |
| Database | SQLite (via built-in `sqlite3`) |
| Frontend | HTML5 + CSS3 + Vanilla JavaScript |
| Fonts | Google Fonts (Inter + Playfair Display) |
| Charts | Custom SVG — no libraries |
| Icons | Unicode emoji |

**Zero npm, zero build tools, zero extra installs** (besides Flask).

---

## 🎨 Design System

| Token | Value |
|-------|-------|
| Primary | Navy `#0D2146` |
| Accent | Gold `#C8892A` |
| Success | Teal `#0C7A6C` |
| Font | Inter (body) + Playfair Display (headings) |
| Border radius | 6 / 10 / 16 / 22px |

---

## 📊 Database Tables

- **applications** — permit, tax, certificate, utility requests
- **grievances** — citizen complaints with AI routing data
- **tax_payments** — online payment records
- **datasets** — open government dataset catalog

Sample data is seeded automatically on first run.

---

## 🔮 Extend for Production

```
Auth:     Aadhaar OTP via UIDAI sandbox API
Payments: Razorpay or PayGov
AI:       Replace keyword router with Claude/Gemini API
Maps:     Leaflet.js + OpenStreetMap
Deploy:   Railway / Render / AWS EC2
```
