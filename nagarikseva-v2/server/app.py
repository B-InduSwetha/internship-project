"""
NagarikSeva - Smart Governance Portal
Backend: Flask + SQLite
Run: python server/app.py
"""

from flask import Flask, request, jsonify, send_from_directory
import sqlite3, uuid, json, os
from datetime import datetime, timedelta
import random

app = Flask(__name__, static_folder='../public', static_url_path='')

DB_PATH = os.path.join(os.path.dirname(__file__), 'nagarikseva.db')

# ── DB INIT ──────────────────────────────────────────────────────────────────

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.executescript("""
    CREATE TABLE IF NOT EXISTS applications (
        id          TEXT PRIMARY KEY,
        ref_number  TEXT UNIQUE NOT NULL,
        name        TEXT NOT NULL,
        aadhaar     TEXT,
        phone       TEXT,
        service_type TEXT NOT NULL,
        category    TEXT NOT NULL,
        ward        TEXT,
        address     TEXT,
        priority    TEXT DEFAULT 'Normal',
        status      TEXT DEFAULT 'Pending',
        fee         INTEGER DEFAULT 0,
        notes       TEXT,
        created_at  TEXT NOT NULL,
        updated_at  TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS grievances (
        id           TEXT PRIMARY KEY,
        ticket_no    TEXT UNIQUE NOT NULL,
        name         TEXT,
        phone        TEXT,
        area         TEXT,
        description  TEXT NOT NULL,
        category     TEXT NOT NULL,
        department   TEXT NOT NULL,
        severity     TEXT DEFAULT 'Medium',
        status       TEXT DEFAULT 'Open',
        eta          TEXT,
        created_at   TEXT NOT NULL,
        updated_at   TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS tax_payments (
        id          TEXT PRIMARY KEY,
        pti_number  TEXT NOT NULL,
        tax_type    TEXT NOT NULL,
        phone       TEXT,
        amount      INTEGER NOT NULL,
        year        TEXT NOT NULL,
        payment_via TEXT DEFAULT 'UPI',
        status      TEXT DEFAULT 'Paid',
        txn_id      TEXT,
        created_at  TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS datasets (
        id          TEXT PRIMARY KEY,
        title       TEXT NOT NULL,
        description TEXT,
        category    TEXT,
        format      TEXT,
        rows_count  INTEGER DEFAULT 0,
        downloads   INTEGER DEFAULT 0,
        updated_at  TEXT,
        license     TEXT DEFAULT 'Open CC0'
    );
    """)

    # Seed datasets if empty
    c.execute("SELECT COUNT(*) FROM datasets")
    if c.fetchone()[0] == 0:
        datasets = [
            ("Road Infrastructure & Quality Index", "Ward-wise road quality scores, pothole count and repair logs 2020–2025.", "Infrastructure", "CSV,API", 12400),
            ("Public Health Facilities Directory", "Locations, capacity and service data for all govt hospitals and PHCs.", "Health", "CSV", 340),
            ("Municipal Budget & Expenditure 2024–25", "Department-wise budget allocation, actual expenditure and variance.", "Finance", "JSON,API", 180),
            ("Real-Time Air Quality Monitoring", "Live AQI from 32 monitoring stations. PM2.5, PM10, NO₂ updated every 15 min.", "Environment", "API", 0),
            ("Water Supply Network & Quality", "Pipeline coverage, supply hours, quality test results by ward.", "Infrastructure", "CSV,JSON", 4800),
            ("Property Tax Collection Records", "Anonymised ward-level tax demand, collection and arrears.", "Finance", "CSV,API", 89000),
            ("Ward-wise Demographic Profile", "Population, literacy and occupational breakdown — 2024 survey.", "Demography", "CSV", 150),
            ("Government School Performance", "Enrollment, dropout rates, pass % and infra scores for 420 schools.", "Education", "CSV,JSON", 420),
        ]
        for i, (title, desc, cat, fmt, rows) in enumerate(datasets):
            c.execute("""INSERT INTO datasets VALUES (?,?,?,?,?,?,?,?,?)""",
                (str(uuid.uuid4()), title, desc, cat, fmt, rows,
                 random.randint(500, 8000), "2025-05-01", "Open CC0"))

    # Seed sample applications
    c.execute("SELECT COUNT(*) FROM applications")
    if c.fetchone()[0] == 0:
        sample_apps = [
            ("BP-2025-04812", "Ramesh Kumar", "9876543210", "Building Construction Permit", "Permits", "Ward 3 – Jubilee Hills", "14 Jubilee Hills Road", "Normal", "Approved", 1500),
            ("TL-2025-03901", "Charminar Textiles", "9123456780", "Trade / Shop License", "Permits", "Ward 1 – Secunderabad", "Shop 4, Main Bazaar", "Normal", "Pending", 800),
            ("WC-2025-05110", "Priya Sharma", "9234567801", "Water Connection", "Utilities", "Ward 2 – Banjara Hills", "Plot 22, Road 5", "Normal", "Under Review", 500),
            ("DC-2025-03910", "Arun Mehta", "9345678012", "Domicile Certificate", "Certificates", "Ward 4 – Kondapur", "Flat 3B, Sunrise Apts", "Urgent", "Pending", 100),
        ]
        for ref, name, phone, svc, cat, ward, addr, pri, status, fee in sample_apps:
            now = datetime.now().isoformat()
            c.execute("""INSERT INTO applications VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (str(uuid.uuid4()), ref, name, None, phone, svc, cat, ward, addr, pri, status, fee, None, now, now))

    # Seed sample grievances
    c.execute("SELECT COUNT(*) FROM grievances")
    if c.fetchone()[0] == 0:
        sample_grv = [
            ("GRV-2025-08901", "Ravi K", "9876500001", "Kondapur", "Garbage not collected for 3 days near Kondapur signal", "Sanitation — Waste Management", "GHMC Sanitation Department", "Medium", "In Progress", "24 hours"),
            ("GRV-2025-08230", "Sunita P", "9876500002", "Gachibowli", "Big road pothole causing accidents near Gachibowli flyover", "Infrastructure — Roads & Potholes", "GHMC Roads & Infrastructure Wing", "High", "Resolved", "—"),
            ("GRV-2025-09100", "Mohan R", "9876500003", "Begumpet", "Water pipeline leakage on Begumpet main road near petrol pump", "Utilities — Water Supply", "HMWSSB Water Board", "High", "Under Review", "6 hours"),
            ("GRV-2025-07541", "Ananya S", "9876500004", "Ameerpet", "Streetlight not working for 2 weeks causing safety issue", "Utilities — Street Lighting", "TSSPDCL Electricity Department", "Medium", "Assigned", "48 hours"),
        ]
        for ticket, name, phone, area, desc, cat, dept, sev, status, eta in sample_grv:
            now = datetime.now().isoformat()
            c.execute("""INSERT INTO grievances VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (str(uuid.uuid4()), ticket, name, phone, area, desc, cat, dept, sev, status, eta, now, now))

    conn.commit()
    conn.close()
    print("✅ Database initialized.")

# ── HELPERS ──────────────────────────────────────────────────────────────────

def row_to_dict(row):
    return dict(row) if row else None

def rows_to_list(rows):
    return [dict(r) for r in rows]

AI_ROUTES = {
    "road":      ("Infrastructure — Roads & Potholes",   "GHMC Roads & Infrastructure Wing",    "48 hours"),
    "pothole":   ("Infrastructure — Roads & Potholes",   "GHMC Roads & Infrastructure Wing",    "48 hours"),
    "footpath":  ("Infrastructure — Roads & Potholes",   "GHMC Roads & Infrastructure Wing",    "48 hours"),
    "garbage":   ("Sanitation — Waste Management",       "GHMC Sanitation Department",          "24 hours"),
    "waste":     ("Sanitation — Waste Management",       "GHMC Sanitation Department",          "24 hours"),
    "trash":     ("Sanitation — Waste Management",       "GHMC Sanitation Department",          "24 hours"),
    "dirty":     ("Sanitation — Waste Management",       "GHMC Sanitation Department",          "24 hours"),
    "water":     ("Utilities — Water Supply",            "HMWSSB Water Board",                  "6 hours"),
    "pipe":      ("Utilities — Water Supply",            "HMWSSB Water Board",                  "6 hours"),
    "leak":      ("Utilities — Water Supply",            "HMWSSB Water Board",                  "6 hours"),
    "drainage":  ("Utilities — Water Supply",            "HMWSSB Water Board",                  "12 hours"),
    "light":     ("Utilities — Street Lighting",         "TSSPDCL Electricity Department",      "48 hours"),
    "electric":  ("Utilities — Electricity",             "TSSPDCL Electricity Department",      "48 hours"),
    "power":     ("Utilities — Electricity",             "TSSPDCL Electricity Department",      "48 hours"),
    "health":    ("Public Health",                       "GHMC Health Department",              "24 hours"),
    "hospital":  ("Public Health",                       "GHMC Health Department",              "24 hours"),
    "mosquito":  ("Public Health",                       "GHMC Health Department",              "24 hours"),
    "park":      ("Horticulture & Parks",                "GHMC Parks & Gardens",                "72 hours"),
    "tree":      ("Horticulture & Parks",                "GHMC Parks & Gardens",                "72 hours"),
    "tax":       ("Revenue — Tax Grievance",             "GHMC Revenue Wing",                   "5 working days"),
    "build":     ("Town Planning",                       "GHMC Town Planning Wing",             "5 working days"),
    "construct": ("Town Planning",                       "GHMC Town Planning Wing",             "5 working days"),
    "encroach":  ("Town Planning",                       "GHMC Town Planning Wing",             "5 working days"),
}

def ai_route(text):
    words = text.lower().split()
    for word in words:
        for key, val in AI_ROUTES.items():
            if key in word:
                return val
    return ("General Public Grievance", "Municipal Grievance Cell", "72 hours")

SERVICE_FEES = {
    "Building Construction Permit": 1500,
    "Trade / Shop License": 800,
    "Event Permit": 500,
    "Hoarding / Signage License": 300,
    "Factory / Industrial License": 1200,
    "Water Connection": 500,
    "Electricity Connection": 600,
    "Birth Certificate": 50,
    "Death Certificate": 50,
    "Domicile Certificate": 100,
    "Income Certificate": 100,
    "Caste Certificate": 100,
    "Property Registration": 0,
    "Property Tax Payment": 0,
}

# ── API ROUTES ────────────────────────────────────────────────────────────────

# ── APPLICATIONS ──

@app.route('/api/applications', methods=['POST'])
def create_application():
    data = request.json
    if not data.get('name') or not data.get('service_type'):
        return jsonify({"error": "Name and service type are required"}), 400

    service = data['service_type']
    category = "Permits"
    if "Certificate" in service or "Record" in service: category = "Certificates"
    elif "Tax" in service or "Payment" in service: category = "Tax"
    elif "Connection" in service or "Utility" in service: category = "Utilities"
    elif "Registration" in service: category = "Property"

    fee = SERVICE_FEES.get(service, 0)
    priority = data.get('priority', 'Normal')
    if 'Urgent' in priority: fee = int(fee * 1.5)
    if 'Tatkal' in priority: fee = int(fee * 2)

    prefix_map = {"Permits":"BP","Certificates":"DC","Tax":"TX","Utilities":"UC","Property":"PR"}
    prefix = prefix_map.get(category, "SV")
    ref = f"{prefix}-2025-{random.randint(10000,99999)}"
    now = datetime.now().isoformat()
    app_id = str(uuid.uuid4())

    conn = get_db()
    conn.execute("""
        INSERT INTO applications VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (app_id, ref, data['name'], data.get('aadhaar'), data.get('phone'),
          service, category, data.get('ward'), data.get('address'),
          priority, 'Pending', fee, data.get('notes'), now, now))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "ref_number": ref, "fee": fee, "status": "Pending"}), 201

@app.route('/api/applications', methods=['GET'])
def get_applications():
    status = request.args.get('status')
    category = request.args.get('category')
    search = request.args.get('search', '')
    conn = get_db()
    query = "SELECT * FROM applications WHERE 1=1"
    params = []
    if status: query += " AND status=?"; params.append(status)
    if category: query += " AND category=?"; params.append(category)
    if search: query += " AND (name LIKE ? OR ref_number LIKE ?)"; params += [f"%{search}%", f"%{search}%"]
    query += " ORDER BY created_at DESC LIMIT 50"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return jsonify(rows_to_list(rows))

@app.route('/api/applications/<ref>', methods=['GET'])
def get_application(ref):
    conn = get_db()
    row = conn.execute("SELECT * FROM applications WHERE ref_number=?", (ref,)).fetchone()
    conn.close()
    if not row: return jsonify({"error": "Application not found"}), 404
    return jsonify(row_to_dict(row))

# ── GRIEVANCES ──

@app.route('/api/grievances', methods=['POST'])
def create_grievance():
    data = request.json
    if not data.get('description') or len(data['description']) < 10:
        return jsonify({"error": "Please describe your complaint in detail"}), 400

    cat, dept, eta = ai_route(data['description'])
    ticket = f"GRV-2025-{random.randint(10000,99999)}"
    now = datetime.now().isoformat()

    conn = get_db()
    conn.execute("""
        INSERT INTO grievances VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
    """, (str(uuid.uuid4()), ticket, data.get('name'), data.get('phone'),
          data.get('area'), data['description'], cat, dept,
          data.get('severity','Medium'), 'Open', eta, now, now))
    conn.commit()
    conn.close()

    return jsonify({"success": True, "ticket_no": ticket, "category": cat,
                    "department": dept, "eta": eta, "status": "Open"}), 201

@app.route('/api/grievances', methods=['GET'])
def get_grievances():
    search = request.args.get('search', '')
    status = request.args.get('status')
    conn = get_db()
    query = "SELECT * FROM grievances WHERE 1=1"
    params = []
    if status: query += " AND status=?"; params.append(status)
    if search: query += " AND (ticket_no LIKE ? OR area LIKE ? OR description LIKE ?)"; params += [f"%{search}%"]*3
    query += " ORDER BY created_at DESC LIMIT 50"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return jsonify(rows_to_list(rows))

@app.route('/api/grievances/<ticket>', methods=['GET'])
def get_grievance(ticket):
    conn = get_db()
    row = conn.execute("SELECT * FROM grievances WHERE ticket_no=?", (ticket,)).fetchone()
    conn.close()
    if not row: return jsonify({"error": "Ticket not found"}), 404
    return jsonify(row_to_dict(row))

# ── TAX PAYMENTS ──

@app.route('/api/tax', methods=['POST'])
def create_tax():
    data = request.json
    if not data.get('pti_number') or not data.get('amount'):
        return jsonify({"error": "PTI number and amount required"}), 400
    txn = f"TXN{random.randint(100000000, 999999999)}"
    now = datetime.now().isoformat()
    conn = get_db()
    conn.execute("""
        INSERT INTO tax_payments VALUES (?,?,?,?,?,?,?,?,?,?)
    """, (str(uuid.uuid4()), data['pti_number'], data.get('tax_type','Property Tax'),
          data.get('phone'), data['amount'], data.get('year','2025-26'),
          data.get('payment_via','UPI'), 'Paid', txn, now))
    conn.commit()
    conn.close()
    return jsonify({"success": True, "txn_id": txn, "status": "Paid", "amount": data['amount']}), 201

# ── DATASETS ──

@app.route('/api/datasets', methods=['GET'])
def get_datasets():
    search = request.args.get('search', '')
    cat = request.args.get('category', '')
    fmt = request.args.get('format', '')
    conn = get_db()
    query = "SELECT * FROM datasets WHERE 1=1"
    params = []
    if search: query += " AND (title LIKE ? OR description LIKE ?)"; params += [f"%{search}%"]*2
    if cat: query += " AND category=?"; params.append(cat)
    if fmt: query += " AND format LIKE ?"; params.append(f"%{fmt}%")
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return jsonify(rows_to_list(rows))

@app.route('/api/datasets/<dataset_id>/download', methods=['POST'])
def download_dataset(dataset_id):
    conn = get_db()
    conn.execute("UPDATE datasets SET downloads = downloads + 1 WHERE id=?", (dataset_id,))
    conn.commit()
    row = conn.execute("SELECT * FROM datasets WHERE id=?", (dataset_id,)).fetchone()
    conn.close()
    if not row: return jsonify({"error": "Dataset not found"}), 404
    return jsonify({"success": True, "downloads": row['downloads']})

# ── DASHBOARD STATS ──

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    conn = get_db()
    today = datetime.now().date().isoformat()

    apps_today = conn.execute("SELECT COUNT(*) FROM applications WHERE created_at LIKE ?", (f"{today}%",)).fetchone()[0]
    apps_total = conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
    resolved   = conn.execute("SELECT COUNT(*) FROM applications WHERE status='Approved'").fetchone()[0]
    pending    = conn.execute("SELECT COUNT(*) FROM grievances WHERE status NOT IN ('Resolved','Closed')").fetchone()[0]
    grv_total  = conn.execute("SELECT COUNT(*) FROM grievances").fetchone()[0]
    tax_total  = conn.execute("SELECT COALESCE(SUM(amount),0) FROM tax_payments WHERE status='Paid'").fetchone()[0]
    ds_total   = conn.execute("SELECT COUNT(*) FROM datasets").fetchone()[0]
    ds_dloads  = conn.execute("SELECT COALESCE(SUM(downloads),0) FROM datasets").fetchone()[0]

    recent_apps = rows_to_list(conn.execute(
        "SELECT ref_number,name,service_type,status,created_at FROM applications ORDER BY created_at DESC LIMIT 5"
    ).fetchall())
    recent_grv = rows_to_list(conn.execute(
        "SELECT ticket_no,area,department,severity,status,created_at FROM grievances ORDER BY created_at DESC LIMIT 5"
    ).fetchall())

    dept_stats = rows_to_list(conn.execute(
        "SELECT department, COUNT(*) as total, SUM(CASE WHEN status='Resolved' THEN 1 ELSE 0 END) as resolved FROM grievances GROUP BY department"
    ).fetchall())

    conn.close()
    return jsonify({
        "apps_today": apps_today, "apps_total": apps_total,
        "resolved": resolved, "open_grievances": pending,
        "grievances_total": grv_total,
        "tax_collected": tax_total,
        "datasets": ds_total, "dataset_downloads": ds_dloads,
        "recent_applications": recent_apps,
        "recent_grievances": recent_grv,
        "dept_stats": dept_stats,
    })

# ── AI ROUTE PREVIEW ──

@app.route('/api/ai/route', methods=['POST'])
def ai_route_preview():
    text = (request.json or {}).get('text', '')
    if len(text) < 5:
        return jsonify({"category": "", "department": "", "eta": ""})
    cat, dept, eta = ai_route(text)
    return jsonify({"category": cat, "department": dept, "eta": eta})

# ── SERVE FRONTEND ──

@app.route('/')
def index():
    return send_from_directory('../public', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('../public', path)

# ── MAIN ──────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    init_db()
    print("\n🏛  NagarikSeva running at http://localhost:5000\n")
    app.run(debug=True, port=5000)
