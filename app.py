"""
app.py — Purologix Water Test Report Server
Run locally:  python3 app.py
Deploy:       Push to GitHub, connect to Render (see render.yaml)
"""

import os
import re
import random
import string
import logging
from datetime import datetime
from flask import Flask, request, render_template, jsonify, abort

from database import init_db, code_exists, save_report, get_report, list_reports
from report_generator import build_report_html
from drive_export import save_to_drive, save_to_drive_simple

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-me-in-production")

CODE_LENGTH = int(os.environ.get("CODE_LENGTH", "6"))   # 6-char alphanumeric by default
ADMIN_KEY   = os.environ.get("ADMIN_KEY", "")           # protect /admin if set


# ─── STARTUP ──────────────────────────────────────────────────────────────────

with app.app_context():
    init_db()


# ─── HELPERS ──────────────────────────────────────────────────────────────────

def generate_code() -> str:
    """Generate a unique alphanumeric access code."""
    chars = string.ascii_uppercase + string.digits
    for _ in range(100):   # retry until unique
        code = "".join(random.choices(chars, k=CODE_LENGTH))
        if not code_exists(code):
            return code
    raise RuntimeError("Could not generate a unique code after 100 attempts.")

def safe_filename(name: str) -> str:
    """Convert customer name to safe filename component."""
    return re.sub(r"[^\w\-]", "_", name.strip())[:40]


# ─── ROUTES ───────────────────────────────────────────────────────────────────

@app.route("/")
def form():
    """Technician input form."""
    return render_template("form.html")


@app.route("/submit", methods=["POST"])
def submit():
    """Receive form data, build report, return access code."""
    data = request.form.to_dict()

    # Basic validation
    if not data.get("customer_name"):
        return jsonify({"error": "Customer name is required."}), 400

    # Generate code
    code = generate_code()

    # Build HTML report
    html = build_report_html(data, code=code)

    # Save to database
    save_report(code, data, html)

    # Save to Google Drive (falls back to local if Drive not configured)
    customer_name = data.get("customer_name", "Customer")
    try:
        dt_raw = data.get("test_date", "")
        dt = datetime.strptime(dt_raw, "%Y-%m-%dT%H:%M") if dt_raw else datetime.now()
    except ValueError:
        dt = datetime.now()

    filename = f"{safe_filename(customer_name)}_{dt.strftime('%Y-%m-%d')}.html"

    try:
        save_to_drive(html, filename)
    except Exception as e:
        logger.warning(f"Drive upload failed ({e}), saving locally.")
        save_to_drive_simple(html, filename)

    logger.info(f"Report created: code={code} customer={customer_name}")

    return jsonify({
        "code": code,
        "url": f"/{code}",
        "full_url": f"https://purologix.com/{code}",
    })


@app.route("/<code>")
def results(code: str):
    """Serve a saved report by its access code."""
    # Accept uppercase alphanumeric codes only
    if not re.match(r"^[A-Z0-9]{4,8}$", code.upper()):
        abort(404)

    report = get_report(code.upper())
    if not report:
        return (
            "<html><body style='font-family:sans-serif;text-align:center;padding:60px'>"
            "<h2>Report not found</h2>"
            "<p>The code <strong>" + code + "</strong> doesn't match any water test report.</p>"
            "<p>Please double-check the code or contact your Purologix technician.</p>"
            "</body></html>",
            404,
        )

    return report["html"], 200, {"Content-Type": "text/html; charset=utf-8"}


@app.route("/admin")
def admin():
    """Simple admin list of recent reports (protect with ADMIN_KEY env var)."""
    if ADMIN_KEY:
        key = request.args.get("key", "")
        if key != ADMIN_KEY:
            abort(403)

    reports = list_reports(limit=200)
    rows = "".join(
        f"<tr>"
        f"<td><a href='/{r['code']}'>{r['code']}</a></td>"
        f"<td>{r['customer_name']}</td>"
        f"<td>{r['address']}</td>"
        f"<td>{r['water_source']}</td>"
        f"<td>{r['created_at']}</td>"
        f"</tr>"
        for r in reports
    )

    return f"""<!DOCTYPE html>
<html><head><meta charset='UTF-8'/>
<title>Purologix Admin</title>
<style>
  body{{font-family:sans-serif;padding:32px;background:#f7fafc}}
  h1{{color:#0b3d6e;margin-bottom:20px}}
  table{{border-collapse:collapse;width:100%;background:white;border-radius:8px;overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,.08)}}
  th{{background:#0b3d6e;color:white;padding:12px 16px;text-align:left;font-size:12px;text-transform:uppercase;letter-spacing:.5px}}
  td{{padding:10px 16px;border-bottom:1px solid #e2e8f0;font-size:14px}}
  tr:last-child td{{border-bottom:none}}
  a{{color:#1a8ccc;text-decoration:none}}
</style>
</head>
<body>
  <h1>Purologix — Recent Reports</h1>
  <table>
    <tr><th>Code</th><th>Customer</th><th>Address</th><th>Water Source</th><th>Created</th></tr>
    {rows}
  </table>
</body></html>"""


# ─── MAIN ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG", "0") == "1")
