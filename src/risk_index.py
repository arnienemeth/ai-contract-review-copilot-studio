"""
Contract risk index (0-100) used in the Copilot Studio workflow
"Process New Contract v2 Python" (Code node, Python 3.12).

The same function body runs inside Copilot Studio. Here it is wrapped so it
can be unit-tested locally:  python -m pytest tests/

Input: the structured output of the "Extract" node (21 fields, values may be
strings such as "10" or "true" - the function is tolerant to that).

Output: points per area, total score, risk level and Dataverse choice codes.
"""

# Dataverse choice values used in the Contract Risk Assessment table
RISK_LEVEL_CODES = {"HIGH": 0, "LOW": 1, "MEDIUM": 2}
APPROVAL_PENDING, APPROVAL_NOT_REQUIRED = 0, 1

# Thresholds calibrated on 39 labelled contracts (92 % agreement)
HIGH_THRESHOLD = 60
MEDIUM_THRESHOLD = 10


def main(inputs):
    d = inputs.get("extract") or {}

    def num(key, default):
        v = d.get(key)
        try:
            return float(v) if v not in (None, "") else default
        except (TypeError, ValueError):
            return default

    def yes(key):
        v = d.get(key)
        return v is True or str(v).strip().lower() in ("true", "yes", "1")

    cap = num("liability_cap_pct", 999)          # missing cap = unlimited
    notice = num("renewal_notice_days", 0)
    term = str(d.get("termination_for_convenience") or "")
    pen = str(d.get("penalties") or "")

    points = {
        # max 25 - liability cap as % of annual fees
        "liability":   25 if cap < 25 else 12 if cap <= 75 else 0,
        # max 20 - can the client exit?
        "termination": 20 if term == "NO" else 10 if term == "YES_WITH_FEE" else 0,
        # max 15 - auto-renewal trap / uncapped price increases
        "renewal":     15 if notice >= 120 or yes("uncapped_price_increase")
                       else 8 if yes("auto_renewal") and notice >= 60 else 0,
        # max 15 - data protection
        "data":        15 if yes("data_outside_eu_us") else 5 if yes("personal_data") else 0,
        # max 10 - one-sided indemnity
        "indemnity":   10 if yes("one_sided_indemnity") else 0,
        # max 10 - vendor owns client-specific outputs
        "ip":          10 if yes("vendor_owns_outputs") else 0,
        # max 5 - no SLA remedy / credits only
        "penalties":   5 if pen == "NONE" else 3 if pen == "CREDITS_ONLY" else 0,
    }

    score = sum(points.values())
    level = ("HIGH" if score >= HIGH_THRESHOLD
             else "MEDIUM" if score >= MEDIUM_THRESHOLD else "LOW")

    return {
        **points,
        "risk_score": score,
        "risk_level": level,
        "risk_level_code": RISK_LEVEL_CODES[level],
        "approval_status_code": APPROVAL_PENDING if level == "HIGH" else APPROVAL_NOT_REQUIRED,
    }
