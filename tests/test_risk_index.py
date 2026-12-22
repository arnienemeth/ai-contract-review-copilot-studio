import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from risk_index import main  # noqa: E402


def score(**fields):
    return main({"extract": fields})


def test_high_risk_medsecure_ctr_2024_015():
    r = score(liability_cap_pct=10, termination_for_convenience="NO",
              renewal_notice_days=180, auto_renewal=True,
              data_outside_eu_us=True, personal_data=True,
              one_sided_indemnity=True, vendor_owns_outputs=True,
              penalties="CREDITS_ONLY")
    assert (r["liability"], r["termination"], r["renewal"], r["data"],
            r["indemnity"], r["ip"], r["penalties"]) == (25, 20, 15, 15, 10, 10, 3)
    assert r["risk_score"] == 98
    assert r["risk_level"] == "HIGH"
    assert r["risk_level_code"] == 0
    assert r["approval_status_code"] == 0


def test_low_risk_only_personal_data():
    r = score(liability_cap_pct=100, termination_for_convenience="YES_NO_FEE",
              renewal_notice_days=30, auto_renewal=False,
              personal_data=True, penalties="BALANCED")
    assert r["risk_score"] == 5
    assert r["risk_level"] == "LOW"
    assert r["approval_status_code"] == 1


def test_values_sent_as_strings_are_accepted():
    r = score(liability_cap_pct="10", termination_for_convenience="NO",
              renewal_notice_days="180", auto_renewal="true",
              data_outside_eu_us="true", one_sided_indemnity="yes",
              vendor_owns_outputs="1", penalties="CREDITS_ONLY")
    assert r["risk_score"] == 98


def test_missing_liability_cap_means_unlimited():
    assert score()["liability"] == 0


def test_thresholds():
    # 10 points -> MEDIUM, 9 points -> LOW
    assert score(termination_for_convenience="YES_WITH_FEE")["risk_level"] == "MEDIUM"
    assert score(one_sided_indemnity=False, penalties="CREDITS_ONLY",
                 personal_data=True)["risk_level"] == "LOW"
    # 60 points -> HIGH
    r = score(liability_cap_pct=10, termination_for_convenience="NO",
              renewal_notice_days=150)
    assert r["risk_score"] == 60 and r["risk_level"] == "HIGH"
