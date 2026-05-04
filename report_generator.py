"""
report_generator.py — Builds a branded HTML results page from form data.
Copy sourced from Purologix Water Test Result Copy Library.
"""

import os
from datetime import datetime

COMPANY_NAME    = os.environ.get("COMPANY_NAME",    "Purologix")
CONTACT_PHONE   = os.environ.get("CONTACT_PHONE",   "(919) 000-0000")
CONTACT_WEBSITE = os.environ.get("CONTACT_WEBSITE", "purologix.com")
CONTACT_EMAIL   = os.environ.get("CONTACT_EMAIL",   "info@purologix.com")

# ─── CLASSIFICATION ────────────────────────────────────────────────────────────
# Each entry: (max_val, level_idx, label, color)

THRESHOLDS = {
    "free_chlorine": [
        (0.20,  0, "Low / Safe",             "green"),
        (0.80,  1, "Moderate",               "yellow"),
        (9999,  2, "High / Action Required", "red"),
    ],
    "chloramine": [
        (0.30,  0, "Low / Safe",             "green"),
        (1.00,  1, "Moderate",               "yellow"),
        (9999,  2, "High / Action Required", "red"),
    ],
    "ph": [
        (3.00,  0, "Extremely Acidic",       "red"),
        (5.00,  1, "Very Acidic",            "red"),
        (5.80,  2, "Highly Acidic",          "red"),
        (6.50,  3, "Acidic",                 "red"),
        (6.90,  4, "Slightly Acidic",        "yellow"),
        (8.00,  5, "Ideal",                  "green"),
        (9999,  6, "Alkaline",               "yellow"),
    ],
    "hardness": [
        (17.0,  0, "Soft",                   "green"),
        (30.0,  1, "Slightly Hard",          "green"),
        (60.0,  2, "Moderately Hard",        "yellow"),
        (120.0, 3, "Hard",                   "red"),
        (170.0, 4, "Very Hard",              "red"),
        (9999,  5, "Extremely Hard",         "red"),
    ],
    "iron": [
        (0.30,  0, "Safe",                   "green"),
        (0.50,  1, "Nuisance Iron",          "yellow"),
        (1.00,  2, "Staining Iron",          "yellow"),
        (5.00,  3, "Very High Iron",         "red"),
        (9999,  4, "Extreme High Iron",      "red"),
    ],
    "alkalinity": [
        (150,   0, "Normal",                 "green"),
        (299,   1, "High",                   "yellow"),
        (9999,  2, "Very High",              "red"),
    ],
    "manganese": [
        (0.00,  0, "None Detected",          "green"),
        (0.04,  1, "Low Level",              "green"),
        (0.09,  2, "Medium / Staining Risk", "yellow"),
        (9999,  3, "High / Action Required", "red"),
    ],
    "nitrate": [
        (5.00,  0, "Low",                    "green"),
        (10.00, 1, "Moderate",               "yellow"),
        (9999,  2, "Very High",              "red"),
    ],
    "heavy_metals": [
        (0.00,  0, "Not Detected",           "green"),
        (0.05,  1, "Trace",                  "yellow"),
        (9999,  2, "Detected",               "red"),
    ],
}


def classify(param_key: str, value: float):
    """Returns (level_idx, label, color)."""
    levels = THRESHOLDS.get(param_key, [])
    for max_val, idx, label, color in levels:
        if value <= max_val:
            return idx, label, color
    last = levels[-1] if levels else (None, 0, "Unknown", "red")
    return last[1], last[2], last[3]


def parse_value(raw: str):
    """Parse a string value to float. Handles HI/LO/ND."""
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
# Per-level copy sourced from Purologix Water Test Result Copy Library.
# Each level has:
#   description  — plain-English explanation shown in the body of the result card
#   treatment    — recommended treatment / next step
#   action       — CTA line; omit (empty string) for safe / no-action levels

CONTENT = {
    "free_chlorine": {
        "display_name": "Free Chlorine",
        "unit": "ppm",
        "levels": [
            {   # Level 0 — Low / Safe (0–0.20)
                "description": "Your free chlorine level is very low. This usually means there is little to no chlorine taste or odor in the water. If this is city water, very low chlorine can also mean there may be limited disinfectant protection by the time the water reaches the home.",
                "treatment": "For municipal water, consider retesting to confirm the result. A UV light can add an extra layer of disinfection protection for the home. A Reverse Osmosis drinking water system can provide added protection for drinking water quality.",
                "action": "",
            },
            {   # Level 1 — Moderate (0.21–0.80)
                "description": "Your free chlorine level is in a moderate range. Chlorine is commonly used by municipalities to disinfect water, but it can create a noticeable taste or odor and may dry out skin or hair for some customers.",
                "treatment": "A whole-home carbon filter is recommended to reduce chlorine taste and odor at the point of entry.",
                "action": "Ask your Purologix water specialist whether a carbon filtration system is the right fit for your home.",
            },
            {   # Level 2 — High / Action Required (0.81+)
                "description": "Your free chlorine level is elevated. Higher chlorine levels can create strong taste and odor, may contribute to dry or itchy skin, and can be uncomfortable for people with sensitive skin.",
                "treatment": "A whole-home carbon filtration system is recommended. Coconut shell or bituminous coal based carbon media are commonly used for free chlorine reduction.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
        ],
    },
    "chloramine": {
        "display_name": "Combined Chlorine (Chloramine)",
        "unit": "ppm",
        "levels": [
            {   # Level 0 — Low / Safe (0–0.30)
                "description": "Your chloramine level is very low. This usually means there is little to no chloramine taste or odor in the water. If this is city water, very low disinfectant levels may be worth confirming with a retest.",
                "treatment": "For municipal water, consider retesting to confirm consistency. A UV light can add an extra layer of disinfection protection for the home. A Reverse Osmosis drinking water system can provide added protection for drinking water quality.",
                "action": "",
            },
            {   # Level 1 — Moderate (0.31–1.00)
                "description": "Your chloramine level is moderate. Chloramine is used by many municipalities as a disinfectant, but it can create chemical taste or odor and is harder to remove than standard chlorine.",
                "treatment": "A properly sized carbon filtration system is recommended to reduce chloramine taste and odor. Chloramine reduction typically requires more carbon contact time than free chlorine reduction.",
                "action": "Ask your Purologix water specialist which carbon system size is appropriate for your home and flow rate.",
            },
            {   # Level 2 — High / Action Required (1.01+)
                "description": "Your chloramine level is elevated. Higher chloramine levels may contribute to chemical taste and odor, dry hair, irritated skin, and discomfort for sensitive skin conditions.",
                "treatment": "A larger whole-home carbon filtration system using catalytic carbon is recommended for effective chloramine reduction. Catalytic carbon is better suited for chloramine than standard coconut shell carbon.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
        ],
    },
    "ph": {
        "display_name": "pH",
        "unit": "pH",
        "levels": [
            {   # Level 0 — Extremely Acidic (below 3.0)
                "description": "Your water is extremely acidic. At this level, the water can be highly corrosive and may prevent other treatment equipment from working properly. This is a serious water chemistry concern.",
                "treatment": "A water professional should evaluate the full system before recommending treatment. Chemical injection or a properly sized neutralization system may be required before other filtration equipment can perform correctly.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
            {   # Level 1 — Very Acidic (3.0–5.0)
                "description": "Your water is very acidic and can be highly corrosive to plumbing, fixtures, and metal components such as copper, brass, and lower grade steel. This level can shorten the life of pipes and water-using equipment.",
                "treatment": "Chemical injection or an acid neutralizer using sacrificial media is recommended. Larger tanks may be needed to provide proper contact time.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
            {   # Level 2 — Highly Acidic (5.1–5.8)
                "description": "Your water is highly acidic and may be aggressive toward plumbing, fixtures, and appliances. Left untreated, it can contribute to corrosion and premature equipment wear.",
                "treatment": "Chemical injection or an acid neutralizer using sacrificial media is recommended. Tank size should be selected to provide enough contact time for correction.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
            {   # Level 3 — Acidic (5.9–6.5)
                "description": "Your water is acidic. This can contribute to corrosion and may also make iron and manganese problems harder to treat. Iron treatment typically works best when pH is at least 6.8, and manganese treatment typically needs a higher pH.",
                "treatment": "A 1.5 cubic foot acid neutralizer is commonly recommended. If iron or manganese is present, pH correction is an important first step before mineral filtration.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
            {   # Level 4 — Slightly Acidic (6.51–6.90)
                "description": "Your water is slightly acidic. This range generally meets the minimum pH range commonly used for drinking water guidance, but it can still be mildly corrosive and may affect treatment performance if iron is present.",
                "treatment": "Treatment may be recommended depending on iron, manganese, staining, plumbing material, and customer concerns. Purologix may be able to address slight acidity and softening in one compact system using our tank design.",
                "action": "Ask your Purologix water specialist whether pH correction is recommended based on the rest of your results.",
            },
            {   # Level 5 — Ideal (6.91–8.00)
                "description": "Your pH is in an ideal household range. Water in this range is generally well balanced for plumbing, bathing, cooking, appliances, and everyday household use.",
                "treatment": "No pH correction is needed based on this result. Review the rest of the test results to determine whether any filtration, softening, or drinking water treatment is recommended.",
                "action": "",
            },
            {   # Level 6 — Alkaline (above 8.00)
                "description": "Your water is alkaline. Mildly alkaline water is not always a direct health concern, but higher pH can contribute to bitter taste, reduced soap performance, and mineral scale. Many people prefer alkaline drinking water, but the benefits are debated.",
                "treatment": "Treatment depends on the full water profile and the customer goal. Reverse Osmosis drinking water can be customized for different purity and pH preferences. If scale is present, additional treatment may be recommended.",
                "action": "Ask your Purologix water specialist whether treatment is recommended based on the full test results.",
            },
        ],
    },
    "hardness": {
        "display_name": "Total Hardness",
        "unit": "ppm",
        "levels": [
            {   # Level 0 — Soft (0–17)
                "description": "Your water is technically soft. Soft water does not usually cause scale buildup, and no softener is needed for hardness alone. If pH is neutral and no staining is present, this is generally a favorable hardness result.",
                "treatment": "No water softener is needed for hardness. A sediment filter and UV light may be considered for well water protection. A Reverse Osmosis drinking water system can improve drinking water quality by reducing many dissolved contaminants.",
                "action": "",
            },
            {   # Level 1 — Slightly Hard (17.1–30)
                "description": "Your water is slightly hard. You may notice light spotting on dishes, glass, or shower doors, and some customers notice minor effects on skin, hair, or soap performance.",
                "treatment": "A water softener may be recommended if you want to prevent spotting, improve soap performance, and protect water-using appliances over time.",
                "action": "Ask your Purologix water specialist whether a softener makes sense for your home.",
            },
            {   # Level 2 — Moderately Hard (30.1–60)
                "description": "Your water is moderately hard. This can cause water spots, light scale buildup, reduced soap performance, and some hair or skin dryness. It may also increase maintenance needs for water heaters, especially tankless units.",
                "treatment": "A water softener is recommended to remove hardness, reduce spotting, support appliance life, and improve cleaning performance.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
            {   # Level 3 — Hard (60.1–120)
                "description": "Your water is hard. Hard water commonly leaves spots on dishes and shower doors, creates soap scum, reduces cleaning efficiency, and contributes to scale in plumbing and water-using appliances.",
                "treatment": "A water softener is recommended to remove hardness, reduce scale, improve housekeeping, support skin and hair comfort, and help extend the life of water-using appliances.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
            {   # Level 4 — Very Hard (120.1–170)
                "description": "Your water is very hard. This level can create noticeable scale, stubborn water spots, soap scum, reduced detergent performance, and increased wear on water heaters and fixtures.",
                "treatment": "A high-efficiency water softener is recommended. At this hardness level, system efficiency matters because salt and water savings can become significant over time.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
            {   # Level 5 — Extremely Hard (170.1+)
                "description": "Your water is extremely hard. This level is very scale forming and can quickly affect appliances, fixtures, shower heads, valves, and water heaters. Glass, tile, and porcelain surfaces may become difficult to keep clean.",
                "treatment": "A packed bed water softener with countercurrent regeneration is recommended for better hardness reduction, lower hardness leakage, reduced water use, and lower salt cost compared with conventional designs.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
        ],
    },
    "iron": {
        "display_name": "Total Iron",
        "unit": "ppm",
        "levels": [
            {   # Level 0 — Safe (0–0.30)
                "description": "Your iron level is within the safe, non-staining range. Iron is not expected to affect taste, odor, fixtures, laundry, or visible staining at this level.",
                "treatment": "No iron treatment is needed based on this result. Review the rest of the water test to determine whether other treatment is recommended.",
                "action": "",
            },
            {   # Level 1 — Nuisance Iron (0.31–0.50)
                "description": "Your iron level is slightly elevated and may begin to create nuisance staining or discoloration. Iron treatment success depends heavily on pH, hardness, and the type of iron present.",
                "treatment": "If pH is above 7 and hardness is low, a sediment filter, ultrafilter, or iron filter may be appropriate. If pH is below 6.8, pH correction is recommended before iron treatment. A softener may help manage low iron, but it is not always the ideal solution.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
            {   # Level 2 — Staining Iron (0.51–1.00)
                "description": "Your iron level is high enough to cause staining. You may see orange or brown discoloration on fixtures, laundry, toilets, sinks, or tubs. Successful treatment depends on pH and the presence of hardness or manganese.",
                "treatment": "An iron filter is recommended if pH is above 7. If pH is below 6.8, a neutralizer should be included. Depending on the full profile, Purologix may recommend sediment filtration, pH correction, iron filtration, softening, and polishing filtration.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
            {   # Level 3 — Very High Iron (1.01–5.00)
                "description": "Your iron level is very high and requires professional evaluation. Water at this level can create significant staining, discoloration, taste issues, and treatment challenges.",
                "treatment": "A Purologix water specialist should review the full water chemistry before recommending a system. Treatment may require staged filtration, pH correction, oxidation, softening, and polishing filtration.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
            {   # Level 4 — Extreme High Iron (above 5.00)
                "description": "Your iron level is extremely high. This is a severe staining and water quality concern that should be evaluated carefully before equipment is selected.",
                "treatment": "Professional review is required. A custom treatment design may be needed based on pH, hardness, manganese, sediment, flow rate, and the type of iron present.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
        ],
    },
    "alkalinity": {
        "display_name": "Total Alkalinity",
        "unit": "ppm",
        "levels": [
            {   # Level 0 — Normal (0–150)
                "description": "Your alkalinity is in a normal range. Alkalinity helps buffer the water and keep pH more stable. When alkalinity and hardness are balanced, water is generally easier to manage.",
                "treatment": "No treatment is needed for alkalinity based on this result. If pH is outside the desired range, that should be reviewed separately.",
                "action": "",
            },
            {   # Level 1 — High (151–299)
                "description": "Your alkalinity is elevated. High alkalinity can contribute to scaling, taste concerns, or pH management issues depending on the rest of the water chemistry.",
                "treatment": "If alkalinity is contributing to scaling or corrosion concerns, a dealkalizer may be recommended. The full water profile should be reviewed before making a treatment recommendation.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
            {   # Level 2 — Very High (300+)
                "description": "Your alkalinity is very high. This can make pH difficult to manage and may contribute to scale or other water chemistry concerns.",
                "treatment": "A dealkalizer may be recommended. Stainless steel compatibility and chloride levels should be reviewed carefully when selecting treatment.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
        ],
    },
    "manganese": {
        "display_name": "Manganese",
        "unit": "ppm",
        "levels": [
            {   # Level 0 — None Detected (0)
                "description": "No manganese was detected. Manganese is not expected to create staining or discoloration at this level.",
                "treatment": "No manganese treatment is needed based on this result.",
                "action": "",
            },
            {   # Level 1 — Low Level (0.01–0.04)
                "description": "A low level of manganese was detected. This may not create obvious staining yet, but manganese can become noticeable over time and should be reviewed with pH and iron results.",
                "treatment": "Treatment may not be required immediately, but monitoring is recommended. If staining is present, filtration may be needed.",
                "action": "Ask your Purologix water specialist whether monitoring or treatment is recommended.",
            },
            {   # Level 2 — Medium / Staining Risk (0.05–0.09)
                "description": "Your manganese level may create staining risk. Manganese can cause dark brown or black staining and may affect fixtures, laundry, and water appearance.",
                "treatment": "Manganese filtration may be recommended. Successful treatment typically depends on proper pH, often higher than what is required for iron treatment.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
            {   # Level 3 — High / Action Required (0.10+)
                "description": "Your manganese level is elevated and likely to create staining or water appearance concerns. This should be addressed with a treatment plan based on the full water chemistry.",
                "treatment": "Professional review is recommended. Treatment may include pH correction, oxidation, filtration, and polishing depending on the full test results.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
        ],
    },
    "nitrate": {
        "display_name": "Nitrates",
        "unit": "ppm",
        "levels": [
            {   # Level 0 — Low (0–5)
                "description": "Your nitrate level is low based on this screening range. Nitrates are not currently showing as an elevated concern in this result.",
                "treatment": "No nitrate treatment is needed based on this result. Continue periodic testing, especially for private wells.",
                "action": "",
            },
            {   # Level 1 — Moderate (5.1–10)
                "description": "Your nitrate level is moderate and should be watched closely, especially if this is a private well. Nitrate levels can change over time and may require confirmation testing.",
                "treatment": "Retesting or lab confirmation is recommended. Reverse Osmosis drinking water treatment may be considered depending on the household needs and confirmed results.",
                "action": "Ask your Purologix water specialist whether confirmation testing or drinking water treatment is recommended.",
            },
            {   # Level 2 — Very High / Treatment Recommended (10+)
                "description": "Your nitrate level is elevated and treatment is recommended. This is especially important for households with infants, pregnant individuals, or anyone with specific health concerns.",
                "treatment": "A Reverse Osmosis drinking water system is recommended for nitrate reduction at the drinking water point of use. Lab confirmation and professional review are recommended.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
        ],
    },
    "heavy_metals": {
        "display_name": "Heavy Metals",
        "unit": "",
        "levels": [
            {   # Level 0 — Not Detected
                "description": "No significant heavy metals detected — the result you want to see. Retest annually or if you notice any changes in taste, color, or smell.",
                "treatment": "No treatment needed for heavy metals at this time.",
                "action": "",
            },
            {   # Level 1 — Trace
                "description": "Trace levels of heavy metals were detected. Heavy metals accumulate in the body over time, so this warrants follow-up with a detailed lab test.",
                "treatment": "A Reverse Osmosis system is recommended in the meantime as a precautionary measure.",
                "action": "Ask your Purologix water specialist about lab confirmation and drinking water treatment options.",
            },
            {   # Level 2 — Detected
                "description": "Heavy metals detected above safe thresholds. Do not use this water for drinking or cooking until treated.",
                "treatment": "A Reverse Osmosis system is the recommended treatment. Lab analysis should be arranged immediately to identify the specific metals and concentrations.",
                "action": "Contact your Purologix water specialist about recommended next steps for this.",
            },
        ],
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
    address  = form_data.get("address", "")
    source   = form_data.get("water_source", "city")
    raw_date = form_data.get("test_date", "")
    short    = name.split("(")[0].strip()

    try:
        dt = datetime.strptime(raw_date, "%Y-%m-%dT%H:%M")
        display_date = dt.strftime("%B %-d, %Y %-I:%M %p")
    except Exception:
        display_date = raw_date or datetime.now().strftime("%B %-d, %Y")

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

        levels_data = c.get("levels", [])
        if level_idx < len(levels_data):
            lvl = levels_data[level_idx]
        else:
            lvl = levels_data[-1] if levels_data else {"description": "", "treatment": "", "action": ""}

        cs = COLOR_CSS[color]
        unit_str = f" {c['unit']}" if c["unit"] else ""
        disp_val = raw.upper() if raw.upper() in ("HI", "LO", "ND") else f"{value}{unit_str}"

        action_line = lvl.get("action", "")
        action_html = (
            f'<div class="card-action">{action_line}</div>'
            if action_line else ""
        )

        cards += f"""
        <div class="result-card" style="background:{cs['bg']};border-left:5px solid {cs['border']};">
          <div class="card-header">
            <span class="badge" style="background:{cs['badge']};">{label}</span>
            <span class="param-name">{c['display_name']}</span>
            <span class="param-value">{disp_val}</span>
          </div>
          <p class="card-body">{lvl['description']}</p>
          <div class="card-treatment"><strong>Recommended:</strong> {lvl['treatment']}</div>
          {action_html}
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
    .card-body{{font-size:13.5px;line-height:1.7;color:#2d3748;margin-bottom:10px}}
    .card-treatment{{font-size:13px;line-height:1.65;color:#4a5568;padding:10px 14px;background:rgba(0,0,0,.04);border-radius:6px;margin-bottom:6px}}
    .card-treatment strong{{color:#1a2332}}
    .card-action{{font-size:12.5px;font-weight:600;color:#0b3d6e;padding-top:4px}}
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
