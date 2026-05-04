"""
report_generator.py — Builds a branded HTML results page from form data.
"""

import os
from datetime import datetime

COMPANY_NAME    = os.environ.get("COMPANY_NAME",    "Purologix")
CONTACT_PHONE   = os.environ.get("CONTACT_PHONE",   "(919) 000-0000")
CONTACT_WEBSITE = os.environ.get("CONTACT_WEBSITE", "purologix.com")
CONTACT_EMAIL   = os.environ.get("CONTACT_EMAIL",   "info@purologix.com")

# ─── CLASSIFICATION ────────────────────────────────────────────────────────────

THRESHOLDS = {
    "free_chlorine": [
        (0.5,  0, "Low",      "green"),
        (4.0,  1, "Normal",   "yellow"),
        (9999, 2, "High",     "red"),
    ],
    "chloramine": [
        (0.5,  0, "Low",      "green"),
        (2.0,  1, "Moderate", "yellow"),
        (9999, 2, "High",     "red"),
    ],
    "ph": [
        (6.49, 0, "Acidic",   "red"),
        (8.5,  1, "Ideal",    "green"),
        (9999, 2, "Alkaline", "yellow"),
    ],
    "hardness": [
        (60,   0, "Soft",     "green"),
        (180,  1, "Moderate", "yellow"),
        (9999, 2, "Hard",     "red"),
    ],
    "iron": [
        (0.29, 0, "Safe",     "green"),
        (1.0,  1, "Elevated", "yellow"),
        (9999, 2, "High",     "red"),
    ],
    "alkalinity": [
        (40,   0, "Low",      "yellow"),
        (120,  1, "Normal",   "green"),
        (9999, 2, "High",     "red"),
    ],
    "manganese": [
        (0.05, 0, "Safe",     "green"),
        (0.3,  1, "Moderate", "yellow"),
        (9999, 2, "High",     "red"),
    ],
    "nitrate": [
        (3.0,  0, "Low",      "green"),
        (10.0, 1, "Moderate", "yellow"),
        (9999, 2, "High",     "red"),
    ],
    "heavy_metals": [
        (0.0,  0, "Not Detected", "green"),
        (0.05, 1, "Trace",        "yellow"),
        (9999, 2, "Detected",     "red"),
    ],
}

def classify(param_key: str, value: float):
    """Returns (level_idx, label, color)."""
    levels = THRESHOLDS.get(param_key, [])
    for max_val, idx, label, color in levels:
        if value <= max_val:
            return idx, label, color
    return 2, "High", "red"

def parse_value(raw: str):
    """Parse a string value to float. Handles HI/LO."""
    if not raw:
        return None
    raw = raw.strip()
    if raw.upper() in ("HI", "HIGH"):
        return 999.0
    if raw.upper() in ("LO", "LOW", "ND", "0", ""):
        return 0.0
    try:
        return float(raw)
    except ValueError:
        return None

# ─── CONTENT ──────────────────────────────────────────────────────────────────

CONTENT = {
    "free_chlorine": {
        "display_name": "Free Chlorine",
        "unit": "ppm",
        "paragraphs": [
            "Your free chlorine level is very low or undetectable. While this means your water is free of chlorine taste and odor, it may indicate limited disinfection protection — particularly important on a private well. This is generally safe for drinking, but we recommend retesting in a few days to confirm consistency.",
            "Your free chlorine is within the normal range for treated municipal water — right where it should be. There's enough to keep harmful bacteria at bay without causing taste or health concerns. No immediate action needed.",
            "Your free chlorine is above the recommended range. At this concentration you may notice a strong bleach-like taste or odor, and prolonged exposure can cause skin and respiratory irritation. A whole-home carbon filter or under-sink system will bring this to a comfortable level.",
        ]
    },
    "chloramine": {
        "display_name": "Combined Chlorine (Chloramine)",
        "unit": "ppm",
        "paragraphs": [
            "Your chloramine level is very low — either your water uses free chlorine for disinfection or the concentration is negligible. This is a good result. No action needed.",
            "Your water contains a moderate level of chloramines, common in municipal supplies. This is within regulated limits. If you notice a slight chemical taste or odor, a catalytic carbon filter is specifically designed to address chloramines.",
            "Your chloramine level is elevated. High concentrations cause a distinct chemical taste and odor. Standard carbon block filters are often insufficient — a catalytic carbon whole-home or under-sink system is recommended for effective chloramine reduction.",
        ]
    },
    "ph": {
        "display_name": "pH",
        "unit": "pH",
        "paragraphs": [
            "Your water is testing acidic — below the safe pH range. Acidic water can corrode pipes and plumbing fixtures over time, potentially leaching copper or lead into your drinking water. A pH neutralizing filter or calcite media system is the recommended solution.",
            "Your pH is right in the ideal range — balanced, not corrosive, and not prone to scale buildup. No action needed here.",
            "Your water is testing alkaline. While mildly alkaline water isn't a direct health risk, readings above 8.5 can cause a bitter taste, reduce soap effectiveness, and contribute to mineral scale buildup in pipes and appliances.",
        ]
    },
    "hardness": {
        "display_name": "Total Hardness",
        "unit": "ppm (as CaCO₃)",
        "paragraphs": [
            "Your water is soft — low mineral content. Soft water is gentle on skin, hair, and appliances. No treatment needed for hardness, though very soft water can be slightly more corrosive to pipes over time.",
            "Your water is in the moderate hardness range — common and generally not concerning. You may see occasional light mineral deposits, but appliances and water quality are largely unaffected.",
            "Your water is hard. Over time this causes significant scale buildup in pipes, water heaters, and appliances, reducing their efficiency and lifespan. You may also notice dry skin and difficulty lathering. A whole-home water softener is the most effective solution.",
        ]
    },
    "iron": {
        "display_name": "Total Iron",
        "unit": "ppm",
        "paragraphs": [
            "Your iron level is within the safe range — no taste, color, or health concerns at this concentration. No treatment needed. Continue periodic testing, especially if you're on well water.",
            "Your iron level is slightly elevated. You may start noticing a faint metallic taste and occasional reddish-brown staining on sinks or laundry. Worth addressing before it worsens with a targeted iron filter.",
            "Your iron level is high and needs to be addressed. You're likely already seeing a strong metallic taste, orange or brown staining, and possibly discolored water. A whole-home iron filtration system is recommended.",
        ]
    },
    "alkalinity": {
        "display_name": "Total Alkalinity",
        "unit": "ppm (as CaCO₃)",
        "paragraphs": [
            "Your alkalinity is low, which reduces your water's buffering capacity. This makes pH more likely to swing acidic, increasing corrosion risk. A calcite or alkalinity-boosting filter can help stabilize it.",
            "Your alkalinity is in the normal, healthy range — good buffering capacity and stable pH. No action needed.",
            "Your alkalinity is elevated, which can contribute to scale buildup and compound hard water symptoms. A water softener or whole-home treatment system can help address this.",
        ]
    },
    "manganese": {
        "display_name": "Manganese",
        "unit": "ppm",
        "paragraphs": [
            "Your manganese level is below the threshold — no concern. Common in well water but not affecting your water quality at this level. Keep testing periodically.",
            "Your manganese is at a level worth monitoring. You may notice a slightly metallic taste and dark staining starting to appear on fixtures. An oxidizing filter or greensand media system can address this.",
            "Your manganese level exceeds the safe threshold and should be addressed promptly. High manganese is associated with neurological concerns with prolonged exposure, particularly in children. A greensand or oxidizing filter is needed — please reach out for a treatment plan.",
        ]
    },
    "nitrate": {
        "display_name": "Nitrate",
        "unit": "ppm",
        "paragraphs": [
            "Your nitrate level is low and within safe limits. Continue annual testing.",
            "Your nitrate level is moderate — still under the federal limit of 10 ppm, but worth monitoring. A reverse osmosis system is a strong precaution, especially for households with infants or pregnant women.",
            "Your nitrate level exceeds the EPA safe limit of 10 ppm. This is a serious result, particularly dangerous for infants under 6 months. Do not use this water for drinking or cooking until treated. A reverse osmosis or ion exchange system is required.",
        ]
    },
    "heavy_metals": {
        "display_name": "Heavy Metals",
        "unit": "",
        "paragraphs": [
            "No significant heavy metals detected — the result you want to see. Retest annually or if you notice any changes in taste, color, or smell.",
            "Trace levels of heavy metals were detected. Heavy metals accumulate in the body over time, so this warrants follow-up with a detailed lab test. A reverse osmosis system is recommended in the meantime.",
            "Heavy metals detected above safe thresholds. Do not use this water for drinking or cooking. Please reach out immediately so we can arrange a lab analysis and treatment plan.",
        ]
    },
}

CITY_ORDER = ["free_chlorine", "chloramine", "ph", "hardness", "iron", "alkalinity"]
WELL_ORDER = ["free_chlorine", "chloramine", "ph", "hardness", "iron", "alkalinity",
              "manganese", "nitrate", "heavy_metals"]

COLOR_CSS = {
    "green":  {"bg": "#f0fff4", "border": "#22c55e", "badge": "#22c55e"},
    "yellow": {"bg": "#fffbeb", "border": "#f59e0b", "badge": "#f59e0b"},
    "red":    {"bg": "#fff5f5", "border": "#ef4444", "badge": "#ef4444"},
}

# ─── HTML BUILDER ─────────────────────────────────────────────────────────────

def build_report_html(form_data: dict, code: str = "") -> str:
    """Build complete HTML report from submitted form data."""

    name     = form_data.get("customer_name", "Customer").strip()
    email    = form_data.get("customer_email", "")
    phone    = form_data.get("customer_phone", "")
    address  = form_data.get("address", "")
    source   = form_data.get("water_source", "city")
    raw_date = form_data.get("test_date", "")
    short    = name.split("(")[0].strip()

    try:
        dt = datetime.strptime(raw_date, "%Y-%m-%dT%H:%M")
        display_date = dt.strftime("%B %-d, %Y %-I:%M %p")
        file_date = dt.strftime("%Y-%m-%d")
    except Exception:
        display_date = raw_date or datetime.now().strftime("%B %-d, %Y")
        file_date = datetime.now().strftime("%Y-%m-%d")

    is_well = (source == "well")
    param_order = WELL_ORDER if is_well else CITY_ORDER
    water_label = "Well Water" if is_well else "City Water"

    # Build parameter cards
    cards = ""
    for pkey in param_order:
        raw = form_data.get(pkey, "").strip()
        if not raw:
            continue
        value = parse_value(raw)
        if value is None:
            continue

        level_idx, label, color = classify(pkey, value)
        c = CONTENT.get(pkey)
        if not c:
            continue

        cs = COLOR_CSS[color]
        unit_str = f" {c['unit']}" if c["unit"] else ""
        disp_val = raw.upper() if raw.upper() in ("HI", "LO", "ND") else f"{value}{unit_str}"

        cards += f"""
        <div class="result-card" style="background:{cs['bg']};border-left:5px solid {cs['border']};">
          <div class="card-header">
            <span class="badge" style="background:{cs['badge']};">{label}</span>
            <span class="param-name">{c['display_name']}</span>
            <span class="param-value">{disp_val}</span>
          </div>
          <p class="card-body">{c['paragraphs'][level_idx]}</p>
        </div>"""

    code_html = f'<div class="code-banner">Your access code: <strong>{code}</strong></div>' if code else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width,initial-scale=1.0"/>
  <title>{COMPANY_NAME} — Water Report for {short}</title>
  <style>
    *{{box-sizing:border-box;margin:0;padding:0}}
    body{{font-family:'Segoe UI',Arial,sans-serif;background:#f0f4f8;color:#1a2332;min-height:100vh}}
    .header{{background:#0b3d6e;color:white;padding:26px 28px 22px}}
    .header-row{{display:flex;align-items:center;gap:14px;margin-bottom:16px}}
    .logo{{width:44px;height:44px;background:#1a8ccc;border-radius:10px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:15px;color:white;flex-shrink:0}}
    .header h1{{font-size:19px;font-weight:700}}
    .header p{{font-size:12px;opacity:.7;margin-top:2px}}
    .meta{{background:rgba(255,255,255,.1);border-radius:8px;padding:14px 18px;display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px}}
    .meta-item label{{display:block;font-size:10px;text-transform:uppercase;letter-spacing:.7px;opacity:.6;margin-bottom:3px}}
    .meta-item span{{font-size:13px;font-weight:600}}
    .tag{{display:inline-block;background:#1a8ccc;color:white;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.4px;padding:3px 10px;border-radius:20px}}
    .code-banner{{background:#fef3c7;border:1px solid #f59e0b;border-radius:8px;padding:10px 16px;text-align:center;font-size:14px;color:#78350f;margin-bottom:20px}}
    .container{{max-width:720px;margin:0 auto;padding:26px 18px 60px}}
    .intro{{background:white;border-radius:10px;padding:16px 20px;margin-bottom:20px;font-size:13.5px;color:#4a5568;line-height:1.65;border-left:4px solid #1a8ccc;box-shadow:0 1px 4px rgba(0,0,0,.05)}}
    .section-label{{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1px;color:#718096;margin-bottom:12px}}
    .result-card{{border-radius:10px;padding:18px 20px;margin-bottom:12px;box-shadow:0 1px 4px rgba(0,0,0,.05)}}
    .card-header{{display:flex;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:wrap}}
    .badge{{display:inline-block;padding:3px 10px;border-radius:20px;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.4px;color:white;flex-shrink:0}}
    .param-name{{font-size:15px;font-weight:700;color:#1a2332}}
    .param-value{{margin-left:auto;font-size:12px;font-weight:600;color:#4a5568;background:rgba(0,0,0,.06);padding:2px 8px;border-radius:4px}}
    .card-body{{font-size:13.5px;line-height:1.7;color:#2d3748}}
    .footer{{margin-top:28px;padding:20px 22px;background:#0b3d6e;border-radius:10px;color:white;text-align:center}}
    .footer h3{{font-size:15px;margin-bottom:6px}}
    .footer p{{font-size:13px;opacity:.8}}
    .footer a{{color:#7dd3fc;text-decoration:none}}
    .fine{{margin-top:18px;font-size:11px;text-align:center;color:#a0aec0}}
    @media(max-width:480px){{.param-value{{display:none}}.meta{{grid-template-columns:1fr 1fr}}}}
  </style>
</head>
<body>
<div class="header">
  <div class="header-row">
    <div class="logo">PX</div>
    <div><h1>{COMPANY_NAME} Water Quality Report</h1><p>Personalized results from your i-DIP water test</p></div>
  </div>
  <div class="meta">
    <div class="meta-item"><label>Customer</label><span>{short}</span></div>
    <div class="meta-item"><label>Address</label><span>{address}</span></div>
    <div class="meta-item"><label>Test Date</label><span>{display_date}</span></div>
    <div class="meta-item"><label>Water Source</label><span><span class="tag">{water_label}</span></span></div>
  </div>
</div>
<div class="container">
  {code_html}
  <div class="intro">Hi {short}, below are the results from your i-DIP water test along with our recommendations for each parameter. Questions? We're here to help.</div>
  <div class="section-label">Your Results</div>
  {cards}
  <div class="footer">
    <h3>Questions about your results?</h3>
    <p>Call <a href="tel:{CONTACT_PHONE}">{CONTACT_PHONE}</a> &nbsp;·&nbsp; <a href="https://{CONTACT_WEBSITE}">{CONTACT_WEBSITE}</a> &nbsp;·&nbsp; <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a></p>
  </div>
  <p class="fine">Report generated by {COMPANY_NAME} · {display_date}</p>
</div>
</body>
</html>"""
