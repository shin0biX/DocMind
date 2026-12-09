"""Single source of truth for the Kestrelvale Manufacturing benchmark corpus.

Every generated document and the private answer key read their figures from
this module, so the same number cannot drift between documents. Nothing here
is imported by the application; this file exists only for the benchmark.

All monetary amounts are GBP thousands unless a name says otherwise.
"""

from __future__ import annotations

DATASET_VERSION = "1.0.0"
GENERATION_SEED = 20261208

COMPANY = {
    "legal_name": "Kestrelvale Manufacturing Ltd",
    "trading_name": "Kestrelvale",
    "company_number": "08841267",
    "incorporated": "14 June 2011",
    "registered_office": "Unit 7, Brightside Industrial Estate, Sheffield S9 2LR",
    "country_of_incorporation": "England and Wales",
    "sector": "Precision fluid-handling components (manufacture and distribution)",
    "year_end": "31 December",
    "employees_2026": 1254,
    "employees_2025": 1238,
    "employees_average_9m_2026": 1248,
    "sites": "Sheffield (head office and manufacturing) and Leeds (distribution centre)",
}

PEOPLE = {
    "chair": "Margaret Ellery",
    "ceo": "Daniel Okafor",
    "cfo": "Rebecca Thorne",
    "audit_committee_chair": "Priya Raghunathan",
    "remuneration_chair": "Sir Geoffrey Lansdowne",
    "company_secretary": "Helen Marsh",
    "head_of_procurement": "Tomasz Wieczorek",
    "group_financial_controller": "Jonathan Peel",
    "head_of_internal_audit": "Fiona Adeyemi",
    "auditor": "Harrowgate Audit LLP",
    "auditor_location": "Sheffield",
}

SHARES = {
    "ordinary_shares": 40_000_000,
    "nominal_value_pence": 10,
}

# --- Income statement (GBP 000) -------------------------------------------------
IS = {
    2026: {
        "revenue": 156_240,
        "cost_of_sales": 102_880,
        "gross_profit": 53_360,
        "distribution_costs": 18_240,
        "admin_expenses": 21_510,
        "operating_profit": 13_610,
        "finance_costs": 2_180,
        "finance_income": 340,
        "profit_before_tax": 11_770,
        "taxation": 2_940,
        "profit_for_year": 8_830,
        "depreciation_amortisation": 7_420,
        "current_tax": 2_610,
        "deferred_tax": 330,
    },
    2025: {
        "revenue": 148_610,
        "cost_of_sales": 96_470,
        "gross_profit": 52_140,
        "distribution_costs": 17_380,
        "admin_expenses": 20_410,
        "operating_profit": 14_350,
        "finance_costs": 2_610,
        "finance_income": 120,
        "profit_before_tax": 11_860,
        "taxation": 3_180,
        "profit_for_year": 8_680,
        "depreciation_amortisation": 6_930,
        "current_tax": 2_840,
        "deferred_tax": 340,
    },
    2024: {
        "revenue": 139_820,
        "cost_of_sales": 92_310,
        "gross_profit": 47_510,
        "distribution_costs": 16_110,
        "admin_expenses": 19_280,
        "operating_profit": 12_120,
        "finance_costs": 2_240,
        "finance_income": 85,
        "profit_before_tax": 9_965,
        "taxation": 2_340,
        "profit_for_year": 7_625,
        "depreciation_amortisation": 6_480,
        "current_tax": 2_090,
        "deferred_tax": 250,
    },
}

# --- Revenue by destination (GBP 000) -------------------------------------------
DESTINATION = {
    2026: {"United Kingdom": 98_420, "Europe": 39_180, "Rest of world": 18_640},
    2025: {"United Kingdom": 96_240, "Europe": 36_890, "Rest of world": 15_480},
    2024: {"United Kingdom": 91_640, "Europe": 33_180, "Rest of world": 15_000},
}

# --- Segments (GBP 000) ---------------------------------------------------------
SEGMENTS = {
    2026: {
        "Fluid Handling": {"revenue": 74_890, "profit": 8_940, "revenue_prior": 71_240, "profit_prior": 9_240},
        "Precision Seals": {"revenue": 41_260, "profit": 6_120, "revenue_prior": 39_880, "profit_prior": 6_780},
        "Distribution & Service": {"revenue": 26_410, "profit": 1_980, "revenue_prior": 24_600, "profit_prior": 1_990},
        "Industrial Coatings": {"revenue": 13_680, "profit": 1_360, "revenue_prior": 12_890, "profit_prior": 1_270},
    },
    2025: {
        "Fluid Handling": {"revenue": 71_240, "profit": 9_240, "revenue_prior": 66_480, "profit_prior": 7_960},
        "Precision Seals": {"revenue": 39_880, "profit": 6_780, "revenue_prior": 37_260, "profit_prior": 6_040},
        "Distribution & Service": {"revenue": 24_600, "profit": 1_990, "revenue_prior": 22_940, "profit_prior": 1_720},
        "Industrial Coatings": {"revenue": 12_890, "profit": 1_270, "revenue_prior": 13_140, "profit_prior": 1_160},
    },
    2024: {
        "Fluid Handling": {"revenue": 66_480, "profit": 7_960, "revenue_prior": 61_240, "profit_prior": 7_180},
        "Precision Seals": {"revenue": 37_260, "profit": 6_040, "revenue_prior": 34_900, "profit_prior": 5_520},
        "Distribution & Service": {"revenue": 22_940, "profit": 1_720, "revenue_prior": 21_360, "profit_prior": 1_560},
        "Industrial Coatings": {"revenue": 13_140, "profit": 1_160, "revenue_prior": 12_870, "profit_prior": 1_140},
    },
}
CENTRAL_COSTS = {2026: 4_790, 2025: 4_930, 2024: 4_760}

# --- Balance sheet (GBP 000) ----------------------------------------------------
BS = {
    2026: {
        "ppe": 42_180,
        "intangibles": 3_260,
        "right_of_use": 8_940,
        "inventories": 18_940,
        "receivables": 23_350,
        "cash": 12_480,
        "payables": 16_880,
        "lease_liabilities": 9_420,
        "borrowings": 24_000,
        "provisions": 3_150,
        "deferred_tax_liability": 2_480,
        "share_capital": 4_000,
        "retained_earnings": 49_220,
    },
    2025: {
        "ppe": 39_080,
        "intangibles": 3_180,
        "right_of_use": 8_110,
        "inventories": 17_260,
        "receivables": 28_560,
        "cash": 11_240,
        "payables": 16_310,
        "lease_liabilities": 8_760,
        "borrowings": 30_000,
        "provisions": 2_880,
        "deferred_tax_liability": 2_610,
        "share_capital": 4_000,
        "retained_earnings": 42_870,
    },
    2024: {
        "ppe": 36_660,
        "intangibles": 3_050,
        "right_of_use": 8_300,
        "inventories": 16_880,
        "receivables": 28_940,
        "cash": 9_550,
        "payables": 15_900,
        "lease_liabilities": 8_340,
        "borrowings": 33_500,
        "provisions": 2_760,
        "deferred_tax_liability": 2_490,
        "share_capital": 4_000,
        "retained_earnings": 36_390,
    },
}

# --- Cash flow (GBP 000) --------------------------------------------------------
CF = {
    2026: {
        "operating": 21_460,
        "capex": -9_280,
        "dividends": -2_480,
        "borrowings": -6_000,
        "leases": -2_320,
        "fx": -140,
        "opening_cash": 11_240,
        "closing_cash": 12_480,
    },
    2025: {
        "operating": 17_640,
        "capex": -8_120,
        "dividends": -2_200,
        "borrowings": -3_500,
        "leases": -2_180,
        "fx": 50,
        "opening_cash": 9_550,
        "closing_cash": 11_240,
    },
}

DIVIDENDS = {
    2026: {"interim_pence": 3.10, "interim_total": 1_240, "final_pence": 4.10, "final_total": 1_640},
    2025: {"interim_pence": 2.70, "interim_total": 1_080, "final_pence": 3.10, "final_total": 1_240},
}

# --- Supplier spend (GBP 000) ---------------------------------------------------
SUPPLIERS = [
    # name, category, FY2026 spend, FY2025 spend, payment terms, last review
    ("Tarnwell Polymers Ltd", "Polymer seals and valve bodies", 17_940, 18_410, "45 days", "18 Jun 2026"),
    ("Aalton Steel Group", "Stainless bar and plate", 21_360, 20_140, "60 days", "07 Nov 2025"),
    ("Brightwell Logistics Ltd", "Warehousing and transport", 9_480, 8_960, "30 days", "22 Jan 2026"),
    ("Kensington Elastomers Ltd", "FKM and FFKM compounds", 6_220, 6_540, "45 days", "14 Apr 2026"),
    ("All other suppliers (aggregated)", "Indirect and consumables", 47_880, 42_420, "varies", "n/a"),
]
SUPPLIER_TOTAL = sum(s[2] for s in SUPPLIERS)

TARNWELL = {
    "spend_2026": 17_940,
    "spend_2025": 18_410,
    "price_reduction_deed": 4.0,
    "price_reduction_minutes": 4.5,
    "reduction_effective": "1 August 2026",
    "variation_signed": "18 June 2026",
    "variation_effective": "1 July 2026",
    "term_end_original": "28 February 2028",
    "term_end_revised": "28 February 2031",
    "liability_cap_original": 250_000,
    "liability_cap_revised": 750_000,
    "notice_original_days": 90,
    "notice_revised_days": 180,
    "rebate_rate_original": 0.5,
    "rebate_threshold_original": 12_000,
    "rebate_tiers": [(15_000, 1.0), (20_000, 1.5), (25_000, 2.0)],
    "otd_target": 96.0,
    "otd_q3_2026": 94.2,
    "ppm_target": 250,
    "ppm_q3_2026": 310,
    "q3_2026_invoiced": 4_480_000,
    "service_credit_rate": 1.5,
}


def rebate_for(spend_thousands: int) -> tuple[float, int]:
    """Return (rate percent, rebate in GBP) for an annual invoiced value."""
    rate = 0.0
    for threshold, tier_rate in TARNWELL["rebate_tiers"]:
        if spend_thousands >= threshold:
            rate = tier_rate
    return rate, int(round(spend_thousands * rate / 100 * 1000))


REBATE_RATE_2026, REBATE_2026 = rebate_for(TARNWELL["spend_2026"])  # 1.0%, £179,400

# --- Procurement policy ---------------------------------------------------------
POLICY = {
    "code": "PRO-PR-004",
    "version": "4.2",
    "effective": "1 January 2026",
    "superseded_version": "3.1",
    "superseded_effective": "1 March 2023",
    "tender_threshold": 150_000,
    "tender_threshold_old": 250_000,
    "single_source_threshold": 150_000,
    "liability_cap_floor": 500_000,
    "review_interval_months": 24,
    "review_interval_months_old": 36,
    "payment_terms_max_days": 60,
}

# --- Internal audit -------------------------------------------------------------
AUDIT = {
    "period": "1 January 2026 to 30 September 2026",
    "report_date": "28 November 2026",
    "sample_pos": 25,
    "sample_value": 4_200_000,
    "duplicate_payment": 38_400,
    "duplicate_recovered": "14 November 2026",
    "stock_variance": 96_300,
    "missing_modern_slavery": 11,
    "late_pos": ["PO-2026-0412", "PO-2026-0788", "PO-2026-1043"],
    "rebate_unaccrued": REBATE_2026,
}

# --- Technical specification ----------------------------------------------------
VALVE = {
    "baseline_model": "KV-440",
    "revised_model": "KV-440X",
    "baseline_mwp_bar": 25,
    "revised_mwp_bar": 40,
    "baseline_temp_min": -20,
    "baseline_temp_max": 120,
    "revised_temp_min": -30,
    "revised_temp_max": 150,
    "seal_baseline": "FKM",
    "seal_revised": "FFKM",
    "burst_ratio": 4,
    "cycles": 100_000,
    "weight_kg": 2.84,
    "bore_mm": 40,
    "revision": "Rev C",
    "revision_date": "12 September 2026",
}

# --- Board / QBR ----------------------------------------------------------------
BOARD_MEETINGS = ["12 February 2026", "14 May 2026", "18 June 2026", "10 September 2026", "3 December 2026"]

QBR = {
    "quarter": "Q3 2026",
    "date": "22 October 2026",
    "revenue_9m_2026": 116_940,
    "revenue_9m_2025": 111_240,
    "growth_claim": 6.1,
    "savings_claim": 841,
    "spend_claim": 104_200,
}

FACILITY = {
    "type": "revolving credit facility",
    "amount": 40_000_000,
    "maturity": "31 March 2029",
    "lender": "Northbank Commercial plc",
}

INCIDENTS = {
    "storm": {
        "date": "18 January 2026",
        "site": "Sheffield",
        "cost": 400_000,
        "insurance_recovered": 310_000,
        "description": "Storm damage to the roof of Bay 3 at the Sheffield plant; production halted for four days.",
    },
    "port_congestion": {
        "date": "May to July 2026",
        "description": "Congestion at European ports delayed inbound polymer shipments by up to three weeks.",
    },
}


# --- Derived measures -----------------------------------------------------------
def pct(numerator: float, denominator: float) -> float:
    return round(numerator / denominator * 100, 2)


DERIVED = {
    "revenue_growth_2026": pct(IS[2026]["revenue"] - IS[2025]["revenue"], IS[2025]["revenue"]),
    "gross_margin_2026": pct(IS[2026]["gross_profit"], IS[2026]["revenue"]),
    "gross_margin_2025": pct(IS[2025]["gross_profit"], IS[2025]["revenue"]),
    "operating_margin_2026": pct(IS[2026]["operating_profit"], IS[2026]["revenue"]),
    "ebitda_2026": IS[2026]["operating_profit"] + IS[2026]["depreciation_amortisation"],
    "ebitda_margin_2026": pct(
        IS[2026]["operating_profit"] + IS[2026]["depreciation_amortisation"], IS[2026]["revenue"]
    ),
    "effective_tax_rate_2026": pct(IS[2026]["taxation"], IS[2026]["profit_before_tax"]),
    "inventory_days_2026": round(BS[2026]["inventories"] / IS[2026]["cost_of_sales"] * 365, 1),
    "receivable_days_2026": round(BS[2026]["receivables"] / IS[2026]["revenue"] * 365, 1),
    "payable_days_2026": round(BS[2026]["payables"] / IS[2026]["cost_of_sales"] * 365, 1),
    "net_debt_2026": BS[2026]["borrowings"] + BS[2026]["lease_liabilities"] - BS[2026]["cash"],
    "tarnwell_share_of_cogs": pct(TARNWELL["spend_2026"], IS[2026]["cost_of_sales"]),
    "aalton_share_of_cogs": pct(21_360, IS[2026]["cost_of_sales"]),
    "saving_at_deed_rate": int(round(TARNWELL["spend_2026"] / 0.96 * 0.04 * 1000)),
    "saving_at_minutes_rate": int(round(TARNWELL["spend_2026"] / 0.96 * 0.045 * 1000)),
    "service_credit_q3": int(round(TARNWELL["q3_2026_invoiced"] * TARNWELL["service_credit_rate"] / 100)),
    "eps_pence_2026": round(IS[2026]["profit_for_year"] * 100_000 / SHARES["ordinary_shares"], 1),
    "eps_pence_2025": round(IS[2025]["profit_for_year"] * 100_000 / SHARES["ordinary_shares"], 1),
}

# --- Integrity checks -----------------------------------------------------------
def check() -> None:
    for year, row in IS.items():
        assert row["revenue"] - row["cost_of_sales"] == row["gross_profit"], year
        assert row["gross_profit"] - row["distribution_costs"] - row["admin_expenses"] == row["operating_profit"], year
        assert row["operating_profit"] - row["finance_costs"] + row["finance_income"] == row["profit_before_tax"], year
        assert row["profit_before_tax"] - row["taxation"] == row["profit_for_year"], year
        assert sum(DESTINATION[year].values()) == row["revenue"], year
        assert sum(s["revenue"] for s in SEGMENTS[year].values()) == row["revenue"], year
        assert (
            sum(s["profit"] for s in SEGMENTS[year].values()) - CENTRAL_COSTS[year] == row["operating_profit"]
        ), year
    assert BS[2026]["retained_earnings"] == BS[2025]["retained_earnings"] + IS[2026]["profit_for_year"] - 2_480
    assert BS[2025]["retained_earnings"] == BS[2024]["retained_earnings"] + IS[2025]["profit_for_year"] - 2_200
    for year, bal in BS.items():
        assets = bal["ppe"] + bal["intangibles"] + bal["right_of_use"] + bal["inventories"] + bal["receivables"] + bal["cash"]
        liabilities = (
            bal["payables"] + bal["lease_liabilities"] + bal["borrowings"] + bal["provisions"] + bal["deferred_tax_liability"]
        )
        equity = bal["share_capital"] + bal["retained_earnings"]
        assert assets - liabilities == equity, (year, assets, liabilities, equity)
    for year, flow in CF.items():
        total = (
            flow["operating"]
            + flow["capex"]
            + flow["dividends"]
            + flow["borrowings"]
            + flow["leases"]
            + flow["fx"]
        )
        assert flow["opening_cash"] + total == flow["closing_cash"], (year, flow["opening_cash"] + total, flow["closing_cash"])
    assert SUPPLIER_TOTAL == IS[2026]["cost_of_sales"]
    assert REBATE_2026 == 179_400, REBATE_2026
    assert DERIVED["revenue_growth_2026"] == 5.13, DERIVED["revenue_growth_2026"]
    assert DERIVED["inventory_days_2026"] == 67.2, DERIVED["inventory_days_2026"]
    assert DERIVED["ebitda_2026"] == 21_030
    assert DERIVED["service_credit_q3"] == 67_200
    assert CF[2026]["closing_cash"] == BS[2026]["cash"]
    assert CF[2025]["closing_cash"] == BS[2025]["cash"]


if __name__ == "__main__":
    check()
    print("facts consistent")
    for key, value in DERIVED.items():
        print(f"  {key}: {value}")
