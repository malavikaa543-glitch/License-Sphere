import os
import sqlite3
from datetime import datetime, timedelta
import random
from flask import Flask, render_template, request, jsonify, send_from_directory

app = Flask(__name__, template_folder='templates', static_folder='static')
DB_FILE = os.path.join(os.path.dirname(__file__), 'database.db')

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS software_assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            vendor TEXT NOT NULL,
            category TEXT NOT NULL,
            tier TEXT NOT NULL,
            total_seats INTEGER NOT NULL,
            active_seats INTEGER NOT NULL,
            cost_per_seat REAL NOT NULL,
            billing_cycle TEXT NOT NULL,
            annual_spend REAL NOT NULL,
            status TEXT NOT NULL,
            owner_email TEXT NOT NULL,
            icon_slug TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS licenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            software_id INTEGER NOT NULL,
            license_key TEXT NOT NULL,
            license_type TEXT NOT NULL,
            assigned_to_email TEXT,
            department TEXT NOT NULL,
            assigned_date TEXT,
            expiry_date TEXT NOT NULL,
            status TEXT NOT NULL,
            cost REAL NOT NULL,
            FOREIGN KEY (software_id) REFERENCES software_assets (id) ON DELETE CASCADE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            department TEXT NOT NULL,
            role TEXT NOT NULL,
            status TEXT NOT NULL,
            assigned_licenses_count INTEGER DEFAULT 0,
            monthly_cost REAL DEFAULT 0.0,
            joined_date TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contracts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            software_id INTEGER NOT NULL,
            contract_number TEXT UNIQUE NOT NULL,
            vendor TEXT NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            annual_value REAL NOT NULL,
            payment_terms TEXT NOT NULL,
            auto_renew INTEGER NOT NULL DEFAULT 1,
            notice_period_days INTEGER NOT NULL DEFAULT 30,
            status TEXT NOT NULL,
            FOREIGN KEY (software_id) REFERENCES software_assets (id) ON DELETE CASCADE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS renewals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            software_id INTEGER NOT NULL,
            software_name TEXT NOT NULL,
            vendor TEXT NOT NULL,
            renewal_date TEXT NOT NULL,
            days_left INTEGER NOT NULL,
            amount REAL NOT NULL,
            seats INTEGER NOT NULL,
            status TEXT NOT NULL,
            risk_level TEXT NOT NULL,
            recommendation TEXT NOT NULL,
            FOREIGN KEY (software_id) REFERENCES software_assets (id) ON DELETE CASCADE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS optimizations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            software_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            type TEXT NOT NULL,
            description TEXT NOT NULL,
            potential_savings REAL NOT NULL,
            impact TEXT NOT NULL,
            status TEXT NOT NULL,
            action_taken TEXT,
            FOREIGN KEY (software_id) REFERENCES software_assets (id) ON DELETE CASCADE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            actor TEXT NOT NULL,
            target TEXT NOT NULL,
            details TEXT NOT NULL,
            ip_address TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()

    # Seed data if database is empty
    cursor.execute("SELECT COUNT(*) FROM software_assets")
    if cursor.fetchone()[0] == 0:
        seed_database(cursor)
        conn.commit()
        
    conn.close()

def seed_database(cursor):
    # Seed Employees
    departments = ['Engineering', 'Design', 'Product', 'Sales', 'Marketing', 'Legal & Compliance', 'Human Resources', 'Finance']
    employees_data = [
        ("Sarah Jenkins", "sarah.j@acmecorp.com", "Engineering", "Principal Architect", "Active", "2023-01-15"),
        ("Alexander Wright", "alex.w@acmecorp.com", "Engineering", "Senior DevOps Lead", "Active", "2022-11-01"),
        ("Elena Rostova", "elena.r@acmecorp.com", "Design", "VP of Product Design", "Active", "2021-04-10"),
        ("Marcus Vance", "marcus.v@acmecorp.com", "Product", "Head of Product", "Active", "2022-03-01"),
        ("Jessica Chen", "jessica.c@acmecorp.com", "Sales", "Global Account Exec", "Active", "2023-05-12"),
        ("David Miller", "david.m@acmecorp.com", "Marketing", "Growth Director", "Active", "2022-08-20"),
        ("Priya Sharma", "priya.s@acmecorp.com", "Engineering", "Staff Software Engineer", "Active", "2021-09-05"),
        ("Lucas Fernandez", "lucas.f@acmecorp.com", "Design", "Senior Product Designer", "Active", "2023-02-18"),
        ("Samantha Reed", "samantha.r@acmecorp.com", "Legal & Compliance", "General Counsel", "Active", "2020-10-15"),
        ("Michael Chang", "michael.c@acmecorp.com", "Finance", "FP&A Lead", "Active", "2022-01-30"),
        ("Olivia Brooks", "olivia.b@acmecorp.com", "Human Resources", "People Operations Director", "Active", "2021-06-14"),
        ("Daniel Kim", "daniel.k@acmecorp.com", "Sales", "Enterprise SDR Lead", "Active", "2023-07-01"),
    ]
    for emp in employees_data:
        cursor.execute('''
            INSERT INTO employees (name, email, department, role, status, joined_date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', emp)

    # Seed Software Assets
    software_data = [
        ("Salesforce Enterprise", "Salesforce Inc.", "CRM & Sales", "Enterprise", 150, 142, 165.0, "Annual", 297000.0, "Active", "jessica.c@acmecorp.com", "salesforce"),
        ("GitHub Enterprise", "GitHub Inc.", "Developer Tools", "Enterprise", 300, 288, 21.0, "Annual", 75600.0, "Active", "sarah.j@acmecorp.com", "github"),
        ("Adobe Creative Cloud", "Adobe Systems", "Design & Media", "Enterprise", 60, 48, 84.99, "Monthly", 61192.8, "Active", "elena.r@acmecorp.com", "adobe"),
        ("Figma Enterprise", "Figma Inc.", "Design & Prototyping", "Org Tier", 85, 81, 75.0, "Annual", 76500.0, "Active", "lucas.f@acmecorp.com", "figma"),
        ("Slack Enterprise Grid", "Salesforce / Slack", "Collaboration", "Grid", 450, 435, 15.0, "Annual", 81000.0, "Active", "alex.w@acmecorp.com", "slack"),
        ("Jira & Confluence Cloud", "Atlassian", "Project Management", "Premium", 400, 390, 14.5, "Annual", 69600.0, "Active", "marcus.v@acmecorp.com", "atlassian"),
        ("Datadog APM & Logs", "Datadog Inc.", "Infrastructure & Monitoring", "Pro", 120, 92, 180.0, "Annual", 259200.0, "Active", "alex.w@acmecorp.com", "datadog"),
        ("Zoom Workplace", "Zoom Video Comm", "Video Conferencing", "Business", 250, 190, 21.99, "Annual", 65970.0, "Needs Review", "david.m@acmecorp.com", "zoom"),
        ("AWS Business Support", "Amazon Web Services", "Cloud Infrastructure", "Enterprise Support", 1, 1, 15000.0, "Monthly", 180000.0, "Active", "alex.w@acmecorp.com", "aws"),
        ("Notion Enterprise", "Notion Labs", "Productivity & Knowledge", "Enterprise", 200, 160, 18.0, "Annual", 43200.0, "Active", "marcus.v@acmecorp.com", "notion"),
        ("1Password Business", "AgileBits", "Security & Auth", "Business", 400, 385, 7.99, "Annual", 38352.0, "Active", "sarah.j@acmecorp.com", "1password"),
        ("Workday HCM", "Workday Inc.", "Human Resources", "Enterprise", 1, 1, 9500.0, "Monthly", 114000.0, "Active", "olivia.b@acmecorp.com", "workday"),
        ("Snowflake Data Cloud", "Snowflake Inc.", "Data & Analytics", "Capacity", 1, 1, 12000.0, "Monthly", 144000.0, "Active", "priya.s@acmecorp.com", "snowflake"),
        ("Zendesk Suite", "Zendesk", "Customer Support", "Enterprise", 45, 30, 115.0, "Annual", 62100.0, "Needs Review", "jessica.c@acmecorp.com", "zendesk"),
        ("Miro Enterprise", "Miro", "Whiteboarding", "Enterprise", 110, 72, 20.0, "Annual", 26400.0, "Needs Review", "elena.r@acmecorp.com", "miro"),
    ]

    for sw in software_data:
        cursor.execute('''
            INSERT INTO software_assets (name, vendor, category, tier, total_seats, active_seats, cost_per_seat, billing_cycle, annual_spend, status, owner_email, icon_slug)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', sw)

    # Seed Licenses
    cursor.execute("SELECT id, name, category, total_seats, active_seats, cost_per_seat FROM software_assets")
    sw_records = cursor.fetchall()
    
    depts = ['Engineering', 'Design', 'Product', 'Sales', 'Marketing', 'Finance', 'HR', 'Legal']
    today = datetime.now()

    for sw in sw_records:
        sw_id, sw_name, category, total_s, active_s, cost = sw
        # Create assigned licenses
        for i in range(min(active_s, 6)): # sample entries per software
            rnd = random.randint(1000, 9999)
            lic_key = f"LIC-{sw_name[:3].upper()}-2026-{rnd:04d}-X"
            emp_email = employees_data[i % len(employees_data)][1]
            dept = employees_data[i % len(employees_data)][2]
            assigned_dt = (today - timedelta(days=random.randint(10, 300))).strftime('%Y-%m-%d')
            exp_dt = (today + timedelta(days=random.randint(30, 365))).strftime('%Y-%m-%d')
            
            cursor.execute('''
                INSERT INTO licenses (software_id, license_key, license_type, assigned_to_email, department, assigned_date, expiry_date, status, cost)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (sw_id, lic_key, 'Named User', emp_email, dept, assigned_dt, exp_dt, 'Assigned', cost * 12))

        # Create unassigned/available seats
        unassigned = total_s - active_s
        for j in range(min(unassigned, 2)):
            rnd_un = random.randint(1000, 9999)
            lic_key = f"LIC-{sw_name[:3].upper()}-2026-{rnd_un:04d}-UN"
            exp_dt = (today + timedelta(days=random.randint(40, 200))).strftime('%Y-%m-%d')
            cursor.execute('''
                INSERT INTO licenses (software_id, license_key, license_type, assigned_to_email, department, assigned_date, expiry_date, status, cost)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (sw_id, lic_key, 'Floating Pool', None, 'IT Ops Pool', None, exp_dt, 'Unassigned', cost * 12))

    # Seed Contracts
    contracts_data = [
        (1, "CTR-SFDC-2024-88A", "Salesforce Inc.", "2024-01-01", "2027-01-01", 297000.0, "Net 30", 1, 60, "Active"),
        (2, "CTR-GTHB-2025-01C", "GitHub Inc.", "2025-03-15", "2026-03-15", 75600.0, "Net 15", 1, 30, "Active"),
        (3, "CTR-ADBE-2025-99F", "Adobe Systems", "2025-06-01", "2026-06-01", 61192.8, "Net 30", 0, 45, "Pending Renewal"),
        (4, "CTR-FIGM-2024-44D", "Figma Inc.", "2024-09-01", "2026-09-01", 76500.0, "Net 30", 1, 30, "Active"),
        (7, "CTR-DDOG-2024-77E", "Datadog Inc.", "2024-11-15", "2026-11-15", 259200.0, "Quarterly", 1, 60, "Active"),
        (8, "CTR-ZOOM-2023-12B", "Zoom Video Comm", "2025-10-01", "2026-10-01", 65970.0, "Net 30", 0, 30, "Under Review"),
        (9, "CTR-AWS-2024-001", "Amazon Web Services", "2024-01-01", "2027-01-01", 180000.0, "Net 15", 1, 90, "Active"),
        (13, "CTR-SNOW-2025-301", "Snowflake Inc.", "2025-02-01", "2026-02-01", 144000.0, "Net 30", 1, 60, "Active"),
    ]
    for ctr in contracts_data:
        cursor.execute('''
            INSERT INTO contracts (software_id, contract_number, vendor, start_date, end_date, annual_value, payment_terms, auto_renew, notice_period_days, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', ctr)

    # Seed Renewals
    renewals_data = [
        (2, "GitHub Enterprise", "GitHub Inc.", (today + timedelta(days=18)).strftime('%Y-%m-%d'), 18, 75600.0, 300, "Upcoming", "Low Risk", "Auto-renew approved for 300 developer seats."),
        (3, "Adobe Creative Cloud", "Adobe Systems", (today + timedelta(days=42)).strftime('%Y-%m-%d'), 42, 61192.8, 60, "In Review", "Medium Risk", "12 unused licenses detected. Recommend downsizing to 48 seats to save $12,238/yr."),
        (8, "Zoom Workplace", "Zoom Video Comm", (today + timedelta(days=65)).strftime('%Y-%m-%d'), 65, 65970.0, 250, "Action Required", "High Risk", "Utilization dropped to 76%. Transition 60 inactive users to basic free tier."),
        (14, "Zendesk Suite", "Zendesk", (today + timedelta(days=88)).strftime('%Y-%m-%d'), 88, 62100.0, 45, "Pending", "Medium Risk", "15 unassigned seats remaining. Reclaim or renegotiate tier."),
        (15, "Miro Enterprise", "Miro", (today + timedelta(days=105)).strftime('%Y-%m-%d'), 105, 26400.0, 110, "Upcoming", "Low Risk", "Low activity in Sales department. Consolidate to Design & Product teams."),
    ]
    for ren in renewals_data:
        cursor.execute('''
            INSERT INTO renewals (software_id, software_name, vendor, renewal_date, days_left, amount, seats, status, risk_level, recommendation)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', ren)

    # Seed Optimizations
    optimizations_data = [
        (8, "Reclaim Inactive Zoom Licenses", "Unused License", "60 users have not logged into Zoom in over 60 days. Reclaiming these seats will save immediate subscription costs.", 15832.80, "High Impact", "Open", None),
        (15, "Downgrade Idle Miro Seats", "Tier Right-Sizing", "38 Miro seats belong to users with read-only board access over the past quarter. Downgrade to View-Only tier.", 9120.00, "Medium Impact", "Open", None),
        (3, "Eliminate Duplicate Adobe Subscriptions", "Redundancy", "Detected 5 employees holding both Adobe CC full suite and individual Photoshop licenses simultaneously.", 5099.40, "High Impact", "Open", None),
        (7, "Right-Size Datadog APM Host Count", "Capacity Planning", "Current Datadog host commitment exceeds actual EC2 average peak by 28 hosts.", 60480.00, "Critical Impact", "Open", None),
        (14, "Deprovision Terminated Staff Seats in Zendesk", "Offboarding Flag", "15 Zendesk agent seats remain linked to archived user accounts.", 20700.00, "High Impact", "Resolved", "Deallocated 15 agent seats on 2026-07-28"),
        (10, "Consolidate Notion Workspace Tiers", "Workspace Merge", "Marketing sub-team maintains separate paid workspace outside Enterprise Grid umbrella.", 4320.00, "Low Impact", "Open", None),
    ]
    for opt in optimizations_data:
        cursor.execute('''
            INSERT INTO optimizations (software_id, title, type, description, potential_savings, impact, status, action_taken)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', opt)

    # Seed Audit Logs
    audit_data = [
        ("LICENSE_RECLAIMED", "alex.w@acmecorp.com", "Datadog APM", "Reclaimed 5 idle host tokens from staging cluster", "192.168.1.42", (today - timedelta(hours=2)).strftime('%Y-%m-%d %H:%M:%S')),
        ("SOFTWARE_UPDATED", "elena.r@acmecorp.com", "Figma Enterprise", "Updated seat count commitment from 75 to 85 seats", "192.168.1.18", (today - timedelta(hours=5)).strftime('%Y-%m-%d %H:%M:%S')),
        ("RENEWAL_APPROVED", "sarah.j@acmecorp.com", "GitHub Enterprise", "Approved 1-year contract extension ($75,600/yr)", "192.168.1.10", (today - timedelta(days=1, hours=4)).strftime('%Y-%m-%d %H:%M:%S')),
        ("EMPLOYEE_ADDED", "olivia.b@acmecorp.com", "Daniel Kim (Sales)", "Provisioned employee profile with Salesforce & Slack seats", "192.168.1.55", (today - timedelta(days=2)).strftime('%Y-%m-%d %H:%M:%S')),
        ("OPTIMIZATION_EXECUTED", "marcus.v@acmecorp.com", "Zendesk Suite", "Deallocated 15 dormant seats saving $20,700/yr", "192.168.1.23", (today - timedelta(days=3)).strftime('%Y-%m-%d %H:%M:%S')),
        ("CONTRACT_UPLOADED", "samantha.r@acmecorp.com", "Salesforce Enterprise", "Uploaded executed Master Services Agreement (CTR-SFDC-2024-88A)", "192.168.1.99", (today - timedelta(days=5)).strftime('%Y-%m-%d %H:%M:%S')),
        ("POLICY_ALERT", "SYSTEM", "Zoom Workplace", "Triggered low utilization warning (76% active vs capacity)", "127.0.0.1", (today - timedelta(days=6)).strftime('%Y-%m-%d %H:%M:%S')),
    ]
    for log in audit_data:
        cursor.execute('''
            INSERT INTO audit_logs (action, actor, target, details, ip_address, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', log)

# Helper function to record audit entry
def log_audit_action(action, actor, target, details, ip=None):
    if not ip:
        ip = request.remote_addr or '127.0.0.1'
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO audit_logs (action, actor, target, details, ip_address)
        VALUES (?, ?, ?, ?, ?)
    ''', (action, actor, target, details, ip))
    conn.commit()
    conn.close()

# Routes
@app.route('/')
def index():
    return render_template('index.html')

# API Endpoints
@app.route('/api/dashboard', methods=['GET'])
def get_dashboard_summary():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*), SUM(annual_spend), SUM(total_seats), SUM(active_seats) FROM software_assets")
    sw_stats = cursor.fetchone()
    total_sw = sw_stats[0] or 0
    total_spend = sw_stats[1] or 0.0
    total_seats = sw_stats[2] or 0
    active_seats = sw_stats[3] or 0
    utilization_pct = round((active_seats / total_seats * 100), 1) if total_seats > 0 else 0.0

    cursor.execute("SELECT SUM(potential_savings) FROM optimizations WHERE status = 'Open'")
    potential_savings = cursor.fetchone()[0] or 0.0

    cursor.execute("SELECT COUNT(*) FROM renewals WHERE days_left <= 90")
    upcoming_renewals_count = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM employees WHERE status = 'Active'")
    active_employees = cursor.fetchone()[0] or 0

    # Top spending software
    cursor.execute("SELECT id, name, vendor, category, annual_spend, active_seats, total_seats, status FROM software_assets ORDER BY annual_spend DESC LIMIT 5")
    top_software = [dict(row) for row in cursor.fetchall()]

    # Utilization by category
    cursor.execute("SELECT category, SUM(total_seats) as total, SUM(active_seats) as active, SUM(annual_spend) as spend FROM software_assets GROUP BY category ORDER BY spend DESC")
    category_utilization = [dict(row) for row in cursor.fetchall()]

    # Upcoming renewal queue
    cursor.execute("SELECT * FROM renewals ORDER BY days_left ASC LIMIT 5")
    renewal_queue = [dict(row) for row in cursor.fetchall()]

    # High impact optimizations
    cursor.execute("SELECT * FROM optimizations WHERE status = 'Open' ORDER BY potential_savings DESC LIMIT 4")
    quick_savings = [dict(row) for row in cursor.fetchall()]

    # Recent Audit Activity
    cursor.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT 6")
    recent_activity = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return jsonify({
        "metrics": {
            "total_software": total_sw,
            "total_annual_spend": total_spend,
            "total_seats": total_seats,
            "active_seats": active_seats,
            "utilization_rate": utilization_pct,
            "potential_savings": potential_savings,
            "upcoming_renewals_count": upcoming_renewals_count,
            "active_employees": active_employees
        },
        "monthly_spend_chart": [
            {"month": "Jan", "spend": round(total_spend / 12 * 0.91, 2), "projected": round(total_spend / 12 * 0.90, 2)},
            {"month": "Feb", "spend": round(total_spend / 12 * 0.93, 2), "projected": round(total_spend / 12 * 0.92, 2)},
            {"month": "Mar", "spend": round(total_spend / 12 * 0.95, 2), "projected": round(total_spend / 12 * 0.94, 2)},
            {"month": "Apr", "spend": round(total_spend / 12 * 0.97, 2), "projected": round(total_spend / 12 * 0.96, 2)},
            {"month": "May", "spend": round(total_spend / 12 * 0.98, 2), "projected": round(total_spend / 12 * 0.97, 2)},
            {"month": "Jun", "spend": round(total_spend / 12 * 1.00, 2), "projected": round(total_spend / 12 * 0.99, 2)},
            {"month": "Jul", "spend": round(total_spend / 12 * 1.02, 2), "projected": round(total_spend / 12 * 1.01, 2)},
            {"month": "Aug", "spend": round(total_spend / 12 * 1.00, 2), "projected": round(total_spend / 12 * 1.00, 2)},
            {"month": "Sep", "spend": None, "projected": round(total_spend / 12 * 0.95, 2)},
            {"month": "Oct", "spend": None, "projected": round(total_spend / 12 * 0.93, 2)},
            {"month": "Nov", "spend": None, "projected": round(total_spend / 12 * 0.92, 2)},
            {"month": "Dec", "spend": None, "projected": round(total_spend / 12 * 0.90, 2)},
        ],
        "top_software": top_software,
        "category_utilization": category_utilization,
        "renewal_queue": renewal_queue,
        "quick_savings": quick_savings,
        "recent_activity": recent_activity
    })

# Software Asset Endpoints
@app.route('/api/software', methods=['GET', 'POST'])
def manage_software():
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'GET':
        category = request.args.get('category')
        status = request.args.get('status')
        query = request.args.get('q')

        sql = "SELECT * FROM software_assets WHERE 1=1"
        params = []

        if category:
            sql += " AND category = ?"
            params.append(category)
        if status:
            sql += " AND status = ?"
            params.append(status)
        if query:
            sql += " AND (name LIKE ? OR vendor LIKE ? OR owner_email LIKE ?)"
            params.extend([f"%{query}%", f"%{query}%", f"%{query}%"])

        sql += " ORDER BY annual_spend DESC"
        cursor.execute(sql, params)
        items = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return jsonify(items)

    elif request.method == 'POST':
        data = request.json
        name = data.get('name')
        vendor = data.get('vendor')
        category = data.get('category', 'Software')
        tier = data.get('tier', 'Enterprise')
        total_seats = int(data.get('total_seats', 10))
        active_seats = int(data.get('active_seats', 0))
        cost_per_seat = float(data.get('cost_per_seat', 0.0))
        billing_cycle = data.get('billing_cycle', 'Annual')
        status = data.get('status', 'Active')
        owner_email = data.get('owner_email', 'admin@acmecorp.com')
        icon_slug = data.get('icon_slug', 'default')

        annual_spend = total_seats * cost_per_seat * (12 if billing_cycle == 'Monthly' else 1)

        cursor.execute('''
            INSERT INTO software_assets (name, vendor, category, tier, total_seats, active_seats, cost_per_seat, billing_cycle, annual_spend, status, owner_email, icon_slug)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, vendor, category, tier, total_seats, active_seats, cost_per_seat, billing_cycle, annual_spend, status, owner_email, icon_slug))
        sw_id = cursor.lastrowid
        conn.commit()
        conn.close()

        log_audit_action("SOFTWARE_ADDED", owner_email, name, f"Created software asset {name} ({vendor}) with {total_seats} seats")
        return jsonify({"success": True, "id": sw_id, "message": "Software asset created successfully"})

@app.route('/api/software/<int:sw_id>', methods=['GET', 'PUT', 'DELETE'])
def manage_software_detail(sw_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'GET':
        cursor.execute("SELECT * FROM software_assets WHERE id = ?", (sw_id,))
        row = cursor.fetchone()
        conn.close()
        if not row:
            return jsonify({"error": "Software asset not found"}), 404
        return jsonify(dict(row))

    elif request.method == 'PUT':
        data = request.json
        name = data.get('name')
        vendor = data.get('vendor')
        category = data.get('category')
        tier = data.get('tier')
        total_seats = int(data.get('total_seats'))
        active_seats = int(data.get('active_seats'))
        cost_per_seat = float(data.get('cost_per_seat'))
        billing_cycle = data.get('billing_cycle')
        status = data.get('status')
        owner_email = data.get('owner_email')

        annual_spend = total_seats * cost_per_seat * (12 if billing_cycle == 'Monthly' else 1)

        cursor.execute('''
            UPDATE software_assets
            SET name=?, vendor=?, category=?, tier=?, total_seats=?, active_seats=?, cost_per_seat=?, billing_cycle=?, annual_spend=?, status=?, owner_email=?
            WHERE id=?
        ''', (name, vendor, category, tier, total_seats, active_seats, cost_per_seat, billing_cycle, annual_spend, status, owner_email, sw_id))
        conn.commit()
        conn.close()

        log_audit_action("SOFTWARE_UPDATED", owner_email, name, f"Updated software specs for {name}")
        return jsonify({"success": True, "message": "Software asset updated successfully"})

    elif request.method == 'DELETE':
        cursor.execute("SELECT name FROM software_assets WHERE id=?", (sw_id,))
        row = cursor.fetchone()
        name = row['name'] if row else f"ID {sw_id}"

        cursor.execute("DELETE FROM software_assets WHERE id=?", (sw_id,))
        conn.commit()
        conn.close()

        log_audit_action("SOFTWARE_DELETED", "admin@acmecorp.com", name, f"Removed software asset {name}")
        return jsonify({"success": True, "message": "Software asset deleted successfully"})

# Licenses Endpoints
@app.route('/api/licenses', methods=['GET', 'POST'])
def manage_licenses():
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'GET':
        status = request.args.get('status')
        sw_id = request.args.get('software_id')
        cursor.execute('''
            SELECT l.*, s.name as software_name, s.vendor as vendor_name 
            FROM licenses l
            JOIN software_assets s ON l.software_id = s.id
            ORDER BY l.id DESC
        ''')
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return jsonify(rows)

    elif request.method == 'POST':
        data = request.json
        sw_id = data.get('software_id')
        action_type = data.get('action') # 'assign' or 'reclaim'
        lic_id = data.get('license_id')
        email = data.get('assigned_to_email')
        dept = data.get('department', 'Engineering')

        if action_type == 'assign':
            assigned_dt = datetime.now().strftime('%Y-%m-%d')
            cursor.execute('''
                UPDATE licenses 
                SET assigned_to_email = ?, department = ?, assigned_date = ?, status = 'Assigned'
                WHERE id = ?
            ''', (email, dept, assigned_dt, lic_id))
            
            # Update software active_seats count
            cursor.execute("UPDATE software_assets SET active_seats = active_seats + 1 WHERE id = ?", (sw_id,))
            conn.commit()
            
            cursor.execute("SELECT name FROM software_assets WHERE id=?", (sw_id,))
            sw_row = cursor.fetchone()
            sw_name = sw_row['name'] if sw_row else 'Asset'

            log_audit_action("LICENSE_ASSIGNED", "admin@acmecorp.com", sw_name, f"Assigned license seat to {email} ({dept})")

        elif action_type == 'reclaim':
            cursor.execute('''
                UPDATE licenses 
                SET assigned_to_email = NULL, assigned_date = NULL, status = 'Unassigned'
                WHERE id = ?
            ''', (lic_id,))
            
            cursor.execute("UPDATE software_assets SET active_seats = MAX(0, active_seats - 1) WHERE id = ?", (sw_id,))
            conn.commit()

            cursor.execute("SELECT name FROM software_assets WHERE id=?", (sw_id,))
            sw_row = cursor.fetchone()
            sw_name = sw_row['name'] if sw_row else 'Asset'

            log_audit_action("LICENSE_RECLAIMED", "admin@acmecorp.com", sw_name, f"Reclaimed license seat from {email or 'pool'}")

        conn.close()
        return jsonify({"success": True, "message": f"License {action_type}ed successfully"})

# Employees Endpoints
@app.route('/api/employees', methods=['GET', 'POST'])
def manage_employees():
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'GET':
        cursor.execute("SELECT * FROM employees ORDER BY name ASC")
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return jsonify(rows)

    elif request.method == 'POST':
        data = request.json
        name = data.get('name')
        email = data.get('email')
        department = data.get('department')
        role = data.get('role')
        status = data.get('status', 'Active')
        joined_date = datetime.now().strftime('%Y-%m-%d')

        try:
            cursor.execute('''
                INSERT INTO employees (name, email, department, role, status, joined_date)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, email, department, role, status, joined_date))
            conn.commit()
            emp_id = cursor.lastrowid
            conn.close()

            log_audit_action("EMPLOYEE_ADDED", "hr@acmecorp.com", name, f"Added employee {name} ({email}) to {department}")
            return jsonify({"success": True, "id": emp_id, "message": "Employee created successfully"})
        except sqlite3.IntegrityError:
            conn.close()
            return jsonify({"error": "Employee with this email already exists"}), 400

# Contracts Endpoints
@app.route('/api/contracts', methods=['GET'])
def manage_contracts():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT c.*, s.name as software_name
        FROM contracts c
        JOIN software_assets s ON c.software_id = s.id
        ORDER BY c.end_date ASC
    ''')
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(rows)

# Renewals Endpoints
@app.route('/api/renewals', methods=['GET', 'POST'])
def manage_renewals():
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'GET':
        cursor.execute("SELECT * FROM renewals ORDER BY days_left ASC")
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return jsonify(rows)

    elif request.method == 'POST':
        data = request.json
        renewal_id = data.get('id')
        new_status = data.get('status') # Approved, Renegotiated, Cancelled
        notes = data.get('notes', '')

        cursor.execute("UPDATE renewals SET status = ? WHERE id = ?", (new_status, renewal_id))
        cursor.execute("SELECT software_name, vendor FROM renewals WHERE id = ?", (renewal_id,))
        ren = cursor.fetchone()
        conn.commit()
        conn.close()

        sw_name = ren['software_name'] if ren else 'Renewal Item'
        log_audit_action("RENEWAL_ACTION", "procurement@acmecorp.com", sw_name, f"Set renewal status to {new_status}. Note: {notes}")
        return jsonify({"success": True, "message": "Renewal status updated"})

# Optimizations Endpoints
@app.route('/api/optimizations', methods=['GET', 'POST'])
def manage_optimizations():
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'GET':
        cursor.execute("SELECT o.*, s.name as software_name FROM optimizations o JOIN software_assets s ON o.software_id = s.id ORDER BY o.potential_savings DESC")
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return jsonify(rows)

    elif request.method == 'POST':
        data = request.json
        opt_id = data.get('id')
        action_note = data.get('action_taken', 'Optimization executed by admin')

        cursor.execute("UPDATE optimizations SET status = 'Resolved', action_taken = ? WHERE id = ?", (action_note, opt_id))
        cursor.execute("SELECT title, potential_savings FROM optimizations WHERE id = ?", (opt_id,))
        opt = cursor.fetchone()
        conn.commit()
        conn.close()

        title = opt['title'] if opt else 'Optimization'
        savings = opt['potential_savings'] if opt else 0.0
        log_audit_action("OPTIMIZATION_EXECUTED", "admin@acmecorp.com", title, f"Executed cost reduction plan saving ${savings:,.2f}/yr. {action_note}")
        return jsonify({"success": True, "message": "Optimization recommendation executed successfully"})

# Audit Logs Endpoint
@app.route('/api/audit-logs', methods=['GET'])
def get_audit_logs():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT 50")
    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return jsonify(rows)

if __name__ == '__main__':
    init_db()
    print("LicenseSphere Backend running on http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
