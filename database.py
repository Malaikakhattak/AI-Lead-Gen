import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("leads.db")

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            industry TEXT NOT NULL,
            source TEXT NOT NULL,
            budget REAL NOT NULL,
            interactions INTEGER NOT NULL,
            days_since_contact INTEGER NOT NULL,
            pages_viewed INTEGER NOT NULL,
            requested_callback INTEGER NOT NULL,
            probability REAL NOT NULL,
            category TEXT NOT NULL,
            recommendation TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        conn.commit()

def add_lead(lead, prediction, recommendation):
    with connect() as conn:
        conn.execute("""
        INSERT INTO leads
        (name,email,industry,source,budget,interactions,days_since_contact,
         pages_viewed,requested_callback,probability,category,recommendation)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            lead["name"], lead["email"], lead["industry"], lead["source"],
            lead["budget"], lead["interactions"], lead["days_since_contact"],
            lead["pages_viewed"], lead["requested_callback"],
            prediction["probability"], prediction["category"], recommendation
        ))
        conn.commit()

def get_leads(limit=None):
    with connect() as conn:
        if limit:
            rows = conn.execute("SELECT * FROM leads ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM leads ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]

def get_lead(lead_id):
    with connect() as conn:
        row = conn.execute("SELECT * FROM leads WHERE id=?", (lead_id,)).fetchone()
    return dict(row) if row else None

def get_dashboard_stats():
    with connect() as conn:
        total = conn.execute("SELECT COUNT(*) FROM leads").fetchone()[0]
        high = conn.execute("SELECT COUNT(*) FROM leads WHERE category='High'").fetchone()[0]
        avg = conn.execute("SELECT AVG(probability) FROM leads").fetchone()[0] or 0
        budget = conn.execute("SELECT SUM(budget) FROM leads WHERE category='High'").fetchone()[0] or 0
        source_rows = conn.execute("""
            SELECT source, COUNT(*) AS count FROM leads GROUP BY source ORDER BY count DESC
        """).fetchall()
    return {"total": total, "high": high, "average": round(avg * 100, 1),
            "high_budget": round(budget, 2),
            "sources": [{"source": r["source"], "count": r["count"]} for r in source_rows]}

def seed_demo_data():
    with connect() as conn:
        count = conn.execute("SELECT COUNT(*) FROM leads").fetchone()[0]
    if count:
        return
    from model import predict_lead
    from insights import make_recommendation
    samples = [
        ("Ayesha Khan","ayesha@example.com","Real Estate","Google Ads",85000,8,1,9,1),
        ("Hamza Ali","hamza@example.com","E-commerce","Facebook Ads",25000,2,18,2,0),
        ("Sara Ahmed","sara@example.com","Real Estate","Website",120000,6,3,7,1),
        ("Usman Raza","usman@example.com","Services","Instagram",15000,1,25,1,0),
        ("Noor Fatima","noor@example.com","E-commerce","Google Ads",45000,5,5,6,0),
        ("Bilal Shah","bilal@example.com","Real Estate","Referral",160000,9,0,12,1),
    ]
    for s in samples:
        lead = dict(zip(["name","email","industry","source","budget","interactions",
                         "days_since_contact","pages_viewed","requested_callback"], s))
        pred = predict_lead(lead)
        rec = make_recommendation(lead, pred)
        add_lead(lead, pred, rec)
