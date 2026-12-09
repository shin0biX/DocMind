"""FY2025 Annual Report content for the benchmark corpus."""

from __future__ import annotations

import facts as F

C = F.COMPANY
P = F.PEOPLE


def _thousands(n: int) -> str:
    return f"{n:,}"


DOCUMENT = {
    "filename": "FY2025_Annual_Report.pdf",
    "kind": "pdf",
    "title": "Annual Report and Accounts 2025",
    "blocks": [
        ("cover", {
            "company": C["legal_name"],
            "doc_type": "Annual Report and Accounts",
            "year": "For the year ended 31 December 2025",
            "meta": [
                ("Company number", C["company_number"]),
                ("Registered office", C["registered_office"]),
                ("Auditor", f"{P['auditor']}, {P['auditor_location']}"),
                ("Approved by the board", "12 March 2026"),
            ],
            "footnote": "This document contains forward-looking statements. Actual outcomes may differ materially.",
        }),
        ("pagebreak",),
        ("h1", "Contents"),
        ("table", {
            "headers": ["Section", "Page"],
            "rows": [
                ["Chair's statement", "3"],
                ["Chief Executive's review", "4"],
                ["Market and operational review", "5"],
                ["Financial review", "6"],
                ["Segmental analysis", "7"],
                ["Key performance indicators", "8"],
                ["Principal risks and uncertainties", "9"],
                ["Going concern and viability", "10"],
                ["Board of directors and governance", "11"],
                ["Directors' report", "12"],
                ["Statement of directors' responsibilities", "13"],
                ["Independent auditor's report", "14"],
                ["Consolidated income statement", "16"],
                ["Consolidated balance sheet", "17"],
                ["Consolidated cash flow statement", "18"],
                ["Notes to the financial statements", "19"],
            ],
            "widths": [120, 20],
            "align": ["LEFT", "RIGHT"],
        }),
        ("p", "Kestrelvale Manufacturing Ltd (the \u201cgroup\u201d) designs, manufactures and distributes precision "
              "fluid-handling components for water utilities, process industries and original equipment "
              "manufacturers. The group operates two sites in the United Kingdom: a manufacturing plant and "
              "head office at Brightside, Sheffield, and a distribution centre at Leeds."),
        ("p", "The financial statements have been prepared in accordance with UK adopted international accounting "
              "standards and the Companies Act 2006. Amounts are presented in thousands of pounds sterling "
              "(\u00a3000) unless stated otherwise."),
        ("pagebreak",),
        ("h1", "Chair's statement"),
        ("p", "Kestrelvale delivered a solid year in 2025 against a backdrop of softer industrial demand in the "
              "second half and continued volatility in stainless steel prices. Revenue grew 6.3% to "
              "\u00a3148.6m (2024: \u00a3139.8m) and operating profit rose to \u00a314.4m (2024: \u00a312.1m). "
              "Profit before tax was \u00a311.9m and profit for the year \u00a38.7m."),
        ("p", "The board recommended a final dividend of 3.10p per ordinary share (2024: 2.80p), taking the total "
              "distribution for the year to 5.80p (2024: 5.10p). The dividend was covered 3.7 times by earnings. "
              "The board's policy remains to grow the ordinary dividend broadly in line with earnings while "
              "retaining sufficient capital to fund the Sheffield modernisation programme."),
        ("p", "Two themes dominated the year. First, the group continued to shift its revenue mix towards "
              "higher-margin aftermarket and service activity, which now represents 16.8% of revenue. Second, "
              "inflation in polymer and stainless steel inputs tested our pricing discipline; gross margin was "
              "maintained at 35.1% only because surcharge mechanisms in the majority of customer contracts "
              "passed through approximately \u00a34.1m of input cost increases."),
        ("p", "The board has been clear that growth must not come at the expense of control. During the year we "
              "commissioned an external review of procurement governance following the deterioration in the "
              "payables ageing profile, and we strengthened the contract register. The internal audit plan for "
              "2026 gives procurement and inventory valuation particular attention."),
        ("p", "On behalf of the board I would like to thank our 1,238 colleagues for their commitment during a "
              "demanding year, and our customers and suppliers for their continued partnership."),
        ("p", f"{P['chair']}\nChair\n12 March 2026"),
        ("pagebreak",),
        ("h1", "Chief Executive's review"),
        ("p", "Our strategy is unchanged: to be the supplier of choice for engineered fluid-handling components "
              "where failure is expensive. That means competing on specification, traceability and delivery "
              "reliability rather than on price alone."),
        ("h2", "What we did in 2025"),
        ("bullets", [
            "Completed the first phase of the Sheffield machining cell replacement, adding 11 CNC centres and "
            "lifting nominal valve-body capacity by 18%.",
            "Extended the KV-440 valve platform into three additional bore sizes and launched the KV-440X "
            "development programme, targeted for release in the second half of 2026.",
            "Consolidated two third-party warehouses into the Leeds distribution centre, reducing external "
            "storage cost by \u00a30.4m on an annualised basis.",
            "Reduced customer-reported defects to 268 parts per million, against 341 in 2024.",
            "Reached 94.6% on-time delivery for the year, short of our 96% target and a reminder that capacity "
            "and planning discipline must improve together.",
        ]),
        ("h2", "Where we fell short"),
        ("p", "Delivery performance in the second half was disappointing. The Leeds consolidation removed "
              "buffer stock at the same time as two high-volume customers increased call-off frequency, and "
              "expediting costs rose by \u00a30.6m. We have since introduced daily capacity reviews and a "
              "formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026."),
        ("p", "Inventory also grew faster than revenue. Closing inventory of \u00a317.3m represented 65 days of "
              "cost of sales, against a target range of 55 to 60 days. A proportion of the increase is "
              "deliberate, reflecting longer lead times for FFKM compounds, but the board has asked management "
              "to reduce working capital by \u00a32m during 2026."),
        ("h2", "2026 priorities"),
        ("numbers", [
            ("Release the KV-440X to series production", "H2 2026"),
            ("Return on-time delivery to at least 96%", "By Q4 2026"),
            ("Reduce inventory days to 60 or below", "By December 2026"),
            ("Complete the procurement control remediation", "By Q3 2026"),
            ("Hold gross margin at or above 34%", "Full year 2026"),
        ]),
        ("p", f"{P['ceo']}\nChief Executive Officer\n12 March 2026"),
        ("pagebreak",),
        ("h1", "Market and operational review"),
        ("p", "Demand from UK water utilities was resilient, supported by the AMP8 capital programme, although "
              "the timing of framework call-offs slipped from Q4 2025 into the first half of 2026. European "
              "process-industry demand weakened in the third quarter and remained subdued. Revenue by "
              "destination is set out in note 3."),
        ("h2", "Manufacturing"),
        ("p", "The Sheffield plant ran at 78% of nominal capacity (2024: 74%). Scrap reduced to 2.9% of material "
              "issued (2024: 3.4%). Energy costs fell \u00a30.3m following the renewal of the supply contract in "
              "April 2025. A roof failure in Bay 3 during a storm in January 2026 interrupted production for "
              "four days; the incident occurred after the balance sheet date and is described in note 18."),
        ("h2", "Distribution"),
        ("p", "The Leeds distribution centre handled 41,200 order lines in 2025, up 9.4%. Stock accuracy measured "
              "by cycle count was 98.1%. The consolidation of external warehouses was completed in September "
              "2025, three weeks later than planned, and generated a one-off cost of \u00a30.2m within "
              "distribution costs."),
        ("h2", "People"),
        ("p", "Average headcount was 1,226 (2024: 1,171) and closing headcount 1,238. Voluntary attrition was "
              "11.2%. The group recognised three trade unions at Sheffield and concluded a two-year pay "
              "agreement in July 2025 providing increases of 4.5% and 3.5%."),
        ("h2", "Quality and certification"),
        ("p", "All three manufacturing value streams retained ISO 9001:2015 certification. The pressure equipment "
              "scope retained PED 2014/68/EU Category II approval. No product recalls were issued during the "
              "year and no regulatory notices were received."),
        ("pagebreak",),
        ("h1", "Financial review"),
        ("p", "Revenue increased 6.3% to \u00a3148.6m, of which 3.9 percentage points came from volume and 2.4 "
              "points from price and surcharge recovery. Gross profit rose to \u00a352.1m, a gross margin of "
              "35.1% (2024: 34.0%). Distribution costs increased \u00a31.3m, reflecting higher order-line volumes "
              "and expediting. Administrative expenses rose \u00a31.1m, of which \u00a30.5m related to the "
              "procurement governance review and \u00a30.3m to the ERP upgrade."),
        ("numbers", [
            ("Revenue", f"\u00a3{F.IS[2025]['revenue']/1000:.1f}m"),
            ("Gross profit", f"\u00a3{F.IS[2025]['gross_profit']/1000:.1f}m"),
            ("Operating profit", f"\u00a3{F.IS[2025]['operating_profit']/1000:.1f}m"),
            ("Profit before tax", f"\u00a3{F.IS[2025]['profit_before_tax']/1000:.1f}m"),
            ("Profit for the year", f"\u00a3{F.IS[2025]['profit_for_year']/1000:.1f}m"),
            ("Basic earnings per share", f"{F.DERIVED['eps_pence_2025']}p"),
            ("Net debt", "\u00a327.5m"),
        ]),
        ("p", "Net finance costs increased to \u00a32.5m (2024: \u00a32.2m) as the group refinanced its revolving "
              "credit facility in March 2025. The effective tax rate was 26.8% (2024: 23.5%), reflecting the "
              "reduced availability of capital allowances following the Sheffield investment."),
        ("h2", "Revenue by destination"),
        ("table", {
            "caption": "Note 3 extract \u2014 revenue by destination (\u00a3000)",
            "headers": ["Destination", "2025", "2024", "Change"],
            "rows": [
                ["United Kingdom", _thousands(F.DESTINATION[2025]["United Kingdom"]), _thousands(F.DESTINATION[2024]["United Kingdom"]), "+5.0%"],
                ["Europe", _thousands(F.DESTINATION[2025]["Europe"]), _thousands(F.DESTINATION[2024]["Europe"]), "+11.2%"],
                ["Rest of world", _thousands(F.DESTINATION[2025]["Rest of world"]), _thousands(F.DESTINATION[2024]["Rest of world"]), "+3.2%"],
                ["Total revenue", _thousands(F.IS[2025]["revenue"]), _thousands(F.IS[2024]["revenue"]), "+6.3%"],
            ],
            "widths": [46, 18, 18, 18],
            "align": ["LEFT", "RIGHT", "RIGHT", "RIGHT"],
        }),
        ("p", "No single customer represented more than 10% of revenue in either year. The ten largest customers "
              "accounted for 34% of revenue (2024: 36%)."),
        ("h2", "Cash flow and funding"),
        ("p", "Operating cash flow was \u00a317.6m (2024: \u00a315.2m), representing 83% of EBITDA. Capital "
              "expenditure of \u00a38.1m comprised the machining cell replacement, the Leeds racking "
              "installation and the ERP upgrade. Net debt reduced to \u00a327.5m (2024: \u00a332.3m)."),
        ("p", "The group holds a \u00a340.0m revolving credit facility with Northbank Commercial plc, maturing "
              "31 March 2029. At 31 December 2025, \u00a310.0m of the facility was undrawn. The facility carries "
              "two financial covenants tested quarterly: net debt to EBITDA not exceeding 2.75 times, and "
              "interest cover of at least 4.0 times."),
        ("pagebreak",),
        ("h1", "Segmental analysis"),
        ("table", {
            "caption": "Operating segments (\u00a3000)",
            "headers": ["Segment", "Revenue 2025", "Revenue 2024", "Profit 2025", "Profit 2024"],
            "rows": [
                ["Fluid Handling", _thousands(F.SEGMENTS[2025]["Fluid Handling"]["revenue"]), _thousands(F.SEGMENTS[2025]["Fluid Handling"]["revenue_prior"]), _thousands(F.SEGMENTS[2025]["Fluid Handling"]["profit"]), _thousands(F.SEGMENTS[2025]["Fluid Handling"]["profit_prior"])],
                ["Precision Seals", _thousands(F.SEGMENTS[2025]["Precision Seals"]["revenue"]), _thousands(F.SEGMENTS[2025]["Precision Seals"]["revenue_prior"]), _thousands(F.SEGMENTS[2025]["Precision Seals"]["profit"]), _thousands(F.SEGMENTS[2025]["Precision Seals"]["profit_prior"])],
                ["Distribution & Service", _thousands(F.SEGMENTS[2025]["Distribution & Service"]["revenue"]), _thousands(F.SEGMENTS[2025]["Distribution & Service"]["revenue_prior"]), _thousands(F.SEGMENTS[2025]["Distribution & Service"]["profit"]), _thousands(F.SEGMENTS[2025]["Distribution & Service"]["profit_prior"])],
                ["Industrial Coatings", _thousands(F.SEGMENTS[2025]["Industrial Coatings"]["revenue"]), _thousands(F.SEGMENTS[2025]["Industrial Coatings"]["revenue_prior"]), _thousands(F.SEGMENTS[2025]["Industrial Coatings"]["profit"]), _thousands(F.SEGMENTS[2025]["Industrial Coatings"]["profit_prior"])],
                ["Central costs", "\u2014", "\u2014", f"({_thousands(F.CENTRAL_COSTS[2025])})", f"({_thousands(F.CENTRAL_COSTS[2024])})"],
                ["Total", _thousands(F.IS[2025]["revenue"]), _thousands(F.IS[2024]["revenue"]), _thousands(F.IS[2025]["operating_profit"]), _thousands(F.IS[2024]["operating_profit"])],
            ],
            "widths": [34, 16, 16, 16, 16],
            "align": ["LEFT", "RIGHT", "RIGHT", "RIGHT", "RIGHT"],
        }),
        ("p", "Fluid Handling grew revenue 7.2% on the back of utility framework call-offs and aftermarket spares. "
              "Precision Seals benefited from a favourable product mix as FFKM-based seal kits replaced "
              "lower-margin FKM equivalents. Distribution & Service growth reflects the warehouse "
              "consolidation and a full year of the service contract won in 2024. Industrial Coatings declined "
              "slightly as a large automotive programme reached end of life."),
        ("p", "Segment profit is stated before central costs, which comprise group functions, board costs and "
              "share-based payments. Segment assets and liabilities are not reported to the chief operating "
              "decision maker and are therefore not disclosed."),
        ("pagebreak",),
        ("h1", "Key performance indicators"),
        ("p", "The board monitors the following measures. Alternative performance measures are not a substitute "
              "for statutory measures and may not be comparable with those of other companies."),
        ("table", {
            "headers": ["Measure", "2025", "2024", "Target"],
            "rows": [
                ["Revenue growth", "6.3%", "4.2%", "5.0%+"],
                ["Gross margin", "35.1%", "34.0%", "34.0%+"],
                ["Operating margin", "9.7%", "8.7%", "9.5%+"],
                ["On-time delivery", "94.6%", "95.9%", "96.0%"],
                ["Customer defects (PPM)", "268", "341", "\u2264 250"],
                ["Inventory days", "65", "62", "55\u201360"],
                ["Receivable days", "70", "76", "60\u201370"],
                ["Reportable accidents", "3", "5", "0"],
            ],
            "widths": [46, 18, 18, 18],
            "align": ["LEFT", "RIGHT", "RIGHT", "RIGHT"],
        }),
        ("p", "Two measures missed target: on-time delivery and inventory days. Both are addressed in the Chief "
              "Executive's review. Customer defects improved but remain above the 250 PPM ceiling, which is also "
              "the contractual threshold applied to critical polymer suppliers."),
        ("pagebreak",),
        ("h1", "Principal risks and uncertainties"),
        ("p", "The board has identified the following principal risks. They are not listed in order of "
              "likelihood, and the board considers that no single risk is presently likely to threaten the "
              "viability of the group."),
        ("risk", {
            "id": "1",
            "title": "Supplier concentration",
            "body": "Polymer seals and valve bodies are sourced principally from Tarnwell Polymers Ltd, which "
                    "accounted for 19.1% of cost of sales in 2025. A sustained interruption at Tarnwell, or an "
                    "adverse commercial dispute, would affect the group's ability to meet customer schedules. "
                    "Mitigation includes dual-tooling for the highest-volume seal families, a six-week buffer "
                    "for critical part numbers, and contractual audit rights. The agreement with Tarnwell runs "
                    "to 28 February 2028 and negotiations to extend it were at an advanced stage at the date of "
                    "this report.",
        }),
        ("risk", {
            "id": "2",
            "title": "Input price volatility",
            "body": "Stainless steel and fluoroelastomer prices are cyclical. Where contracts permit, the group "
                    "passes increases through surcharge mechanisms; where they do not, margin is exposed. A 10% "
                    "movement in stainless steel prices would affect annual cost of sales by approximately "
                    "\u00a32.6m before mitigation.",
        }),
        ("risk", {
            "id": "3",
            "title": "Customer concentration and framework timing",
            "body": "The group's utility customers operate regulated capital programmes. Deferral of framework "
                    "call-offs can move revenue between periods without changing total demand. The order book "
                    "at 31 December 2025 was \u00a341.2m (2024: \u00a338.7m).",
        }),
        ("risk", {
            "id": "4",
            "title": "Product quality and liability",
            "body": "Components are used in pressurised systems. A systematic quality failure could give rise to "
                    "recall, contractual liability or personal injury claims. The group carries product "
                    "liability insurance of \u00a310m per occurrence and maintains design verification and "
                    "batch traceability for every pressure-containing part.",
        }),
        ("risk", {
            "id": "5",
            "title": "Cyber and information security",
            "body": "The ERP upgrade increased the group's dependence on connected systems. A successful "
                    "ransomware attack could halt despatch. Controls include offline backups, multi-factor "
                    "authentication for administrative access and quarterly phishing simulation.",
        }),
        ("risk", {
            "id": "6",
            "title": "Regulatory and compliance",
            "body": "The group is subject to pressure equipment, chemicals, modern slavery and export control "
                    "regulation. Non-compliance could result in prohibition of supply. Compliance is monitored "
                    "by the group compliance committee, which met four times in 2025.",
        }),
        ("risk", {
            "id": "7",
            "title": "Key personnel",
            "body": "Technical capability is concentrated in a small number of process engineers. Succession "
                    "plans exist for all board and senior technical roles.",
        }),
        ("risk", {
            "id": "8",
            "title": "Contract and commercial governance",
            "body": "The external procurement review identified gaps in contract record-keeping and in the "
                    "consistency of approval evidence for single-source awards. A remediation programme is "
                    "underway and is expected to complete by the third quarter of 2026.",
        }),
        ("pagebreak",),
        ("h1", "Going concern and viability"),
        ("p", "The directors have prepared the financial statements on a going concern basis. In reaching this "
              "conclusion they considered the group's forecast cash flows for the twelve months from the date of "
              "approval, the \u00a310.0m undrawn element of the revolving credit facility, and covenant headroom "
              "under a severe but plausible downside scenario. Under that scenario, which assumes a 12% revenue "
              "decline and no mitigation, net debt to EBITDA peaks at 2.1 times against a covenant of 2.75 "
              "times, and the group retains at least \u00a32.8m of liquidity throughout the period."),
        ("p", "The directors have also assessed the group's viability over the five years to 31 December 2030. "
              "The assessment reflects the maturity of the revolving credit facility in March 2029 and assumes "
              "refinancing on comparable terms. The directors have no reason to believe that refinancing will "
              "not be available, but note that it is not committed."),
        ("pagebreak",),
        ("h1", "Board of directors and governance"),
        ("table", {
            "headers": ["Director", "Role", "Appointed"],
            "rows": [
                [P["chair"], "Non-executive Chair", "2019"],
                [P["ceo"], "Chief Executive Officer", "2017"],
                [P["cfo"], "Chief Financial Officer", "2021"],
                [P["audit_committee_chair"], "Non-executive, Audit Committee Chair", "2022"],
                [P["remuneration_chair"], "Non-executive, Remuneration Committee Chair", "2020"],
                [P["company_secretary"], "Company Secretary (not a director)", "2023"],
            ],
            "widths": [34, 44, 20],
            "align": ["LEFT", "LEFT", "RIGHT"],
        }),
        ("p", "The board met eight times during 2025. The Audit Committee met four times and the Remuneration "
              "Committee three times. The Audit Committee is responsible for the integrity of the financial "
              "statements, the relationship with the external auditor, and the internal audit programme. It "
              "comprises two independent non-executive directors and is chaired by Priya Raghunathan, who is a "
              "qualified accountant."),
        ("p", "The group complies with the governance provisions of the UK Corporate Governance Code except in "
              "respect of the senior independent director role, which the board has concluded is not necessary "
              "at its current size."),
        ("pagebreak",),
        ("h1", "Directors' report"),
        ("p", "The directors present their report and the audited financial statements for the year ended "
              "31 December 2025."),
        ("h2", "Dividends"),
        ("p", "An interim dividend of 2.70p per ordinary share was paid on 30 September 2025 (\u00a31,080,000). "
              "The directors recommend a final dividend of 3.10p per ordinary share (\u00a31,240,000), payable "
              "on 29 May 2026 to shareholders on the register at 24 April 2026. This is subject to approval at "
              "the annual general meeting and is not recognised as a liability at the balance sheet date."),
        ("h2", "Employees"),
        ("p", "The average number of employees during the year was 1,226. The group operates a SAYE scheme and "
              "a discretionary bonus plan. Applications for employment by disabled persons are given full and "
              "fair consideration."),
        ("h2", "Supplier payment policy"),
        ("p", "It is the group's policy to agree payment terms with suppliers as part of the commercial "
              "negotiation and to pay in accordance with those terms. The average number of days taken to pay "
              "supplier invoices during the year was 58 days (2024: 54 days). Trade payables at the balance "
              "sheet date represented 60 days of cost of sales."),
        ("h2", "Political and charitable donations"),
        ("p", "The group made no political donations (2024: nil) and charitable donations of \u00a341,000 "
              "(2024: \u00a338,000)."),
        ("h2", "Post balance sheet events"),
        ("p", "On 18 January 2026 a storm damaged the roof of Bay 3 at the Sheffield plant. Production was "
              "interrupted for four days. The group expects to recover the majority of the \u00a30.4m cost "
              "through insurance and has notified its insurer. No adjustment is required to the 2025 financial "
              "statements."),
        ("p", "Negotiations to extend the Tarnwell Polymers Ltd supply agreement beyond February 2028 were at an "
              "advanced stage at the date of this report. The directors expect the revised agreement to be "
              "signed during the first half of 2026."),
        ("h2", "Disclosure of information to the auditor"),
        ("p", "Each of the persons who is a director at the date of approval of this report confirms that, so far "
              "as they are aware, there is no relevant audit information of which the group's auditor is "
              "unaware, and that they have taken all the steps they ought to have taken to make themselves "
              "aware of any relevant audit information and to establish that the auditor is aware of it."),
        ("pagebreak",),
        ("h1", "Statement of directors' responsibilities"),
        ("p", "The directors are responsible for preparing the Annual Report and the financial statements in "
              "accordance with applicable law and regulations. Company law requires the directors to prepare "
              "financial statements for each financial year. Under that law the directors have elected to "
              "prepare the group financial statements in accordance with UK adopted international accounting "
              "standards."),
        ("p", "Under company law the directors must not approve the financial statements unless they are "
              "satisfied that they give a true and fair view of the state of affairs of the group and of the "
              "profit or loss of the group for that period. In preparing these financial statements, the "
              "directors are required to select suitable accounting policies, apply them consistently, make "
              "judgements and estimates that are reasonable and prudent, and state whether applicable "
              "standards have been followed."),
        ("p", "The directors are responsible for keeping adequate accounting records that are sufficient to show "
              "and explain the group's transactions and disclose with reasonable accuracy at any time the "
              "financial position of the group, and for safeguarding the assets of the group and hence for "
              "taking reasonable steps for the prevention and detection of fraud and other irregularities."),
        ("pagebreak",),
        ("h1", "Independent auditor's report to the members of Kestrelvale Manufacturing Ltd"),
        ("h2", "Opinion"),
        ("p", "We have audited the financial statements of Kestrelvale Manufacturing Ltd for the year ended "
              "31 December 2025, which comprise the consolidated income statement, the consolidated balance "
              "sheet, the consolidated cash flow statement, the statement of changes in equity and notes 1 to 18. "
              "The financial reporting framework that has been applied in their preparation is applicable law "
              "and UK adopted international accounting standards."),
        ("p", "In our opinion the financial statements give a true and fair view of the state of the group's "
              "affairs as at 31 December 2025 and of the group's profit for the year then ended, and have been "
              "properly prepared in accordance with UK adopted international accounting standards."),
        ("h2", "Basis for opinion"),
        ("p", "We conducted our audit in accordance with International Standards on Auditing (UK). Our "
              "responsibilities under those standards are further described in the auditor's responsibilities "
              "section of our report. We are independent of the group in accordance with the ethical "
              "requirements that are relevant to our audit, and we have fulfilled our other ethical "
              "responsibilities in accordance with these requirements. We believe that the audit evidence we "
              "have obtained is sufficient and appropriate to provide a basis for our opinion."),
        ("h2", "Key audit matters"),
        ("p", "Valuation of inventories. Inventories of \u00a317.3m include slow-moving and obsolete components. "
              "Judgement is required in assessing net realisable value, particularly for legacy seal families "
              "and for stock held for customers whose programmes have ended. Our procedures included "
              "attendance at the year-end count at both sites, testing of standard cost build-up, and "
              "challenge of the provision model against post-year-end sales. We found the provision to be "
              "within an acceptable range."),
        ("p", "Recognition of supplier rebates. Rebates of \u00a392,000 were recognised in cost of sales, based "
              "on contractual tier thresholds and invoiced volumes. Our procedures included agreeing the "
              "contract terms, recalculating the entitlement and confirming the balance with the supplier."),
        ("h2", "Conclusions relating to going concern"),
        ("p", "In auditing the financial statements, we have concluded that the directors' use of the going "
              "concern basis of accounting in the preparation of the financial statements is appropriate. Based "
              "on the work we have performed, we have not identified any material uncertainties relating to "
              "events or conditions that, individually or collectively, may cast significant doubt on the "
              "group's ability to continue as a going concern for a period of at least twelve months from when "
              "the financial statements are authorised for issue."),
        ("h2", "Other information"),
        ("p", "The directors are responsible for the other information. Our opinion on the financial statements "
              "does not cover the other information and, except to the extent otherwise explicitly stated in "
              "our report, we do not express any form of assurance conclusion thereon."),
        ("h2", "Opinions on other matters prescribed by the Companies Act 2006"),
        ("p", "In our opinion, based on the work undertaken in the course of the audit, the information given in "
              "the strategic report and the directors' report for the financial year for which the financial "
              "statements are prepared is consistent with the financial statements, and those reports have been "
              "prepared in accordance with applicable legal requirements."),
        ("p", f"{P['auditor']}\nChartered Accountants and Statutory Auditor\n{P['auditor_location']}, "
              f"United Kingdom\n12 March 2026"),
        ("pagebreak",),
        ("h1", "Consolidated income statement"),
        ("p", "For the year ended 31 December 2025"),
        ("table", {
            "headers": ["", "2025", "2024"],
            "rows": [
                ["Revenue", _thousands(F.IS[2025]["revenue"]), _thousands(F.IS[2024]["revenue"])],
                ["Cost of sales", f"({_thousands(F.IS[2025]['cost_of_sales'])})", f"({_thousands(F.IS[2024]['cost_of_sales'])})"],
                ["Gross profit", _thousands(F.IS[2025]["gross_profit"]), _thousands(F.IS[2024]["gross_profit"])],
                ["Distribution costs", f"({_thousands(F.IS[2025]['distribution_costs'])})", f"({_thousands(F.IS[2024]['distribution_costs'])})"],
                ["Administrative expenses", f"({_thousands(F.IS[2025]['admin_expenses'])})", f"({_thousands(F.IS[2024]['admin_expenses'])})"],
                ["Operating profit", _thousands(F.IS[2025]["operating_profit"]), _thousands(F.IS[2024]["operating_profit"])],
                ["Finance costs", f"({_thousands(F.IS[2025]['finance_costs'])})", f"({_thousands(F.IS[2024]['finance_costs'])})"],
                ["Finance income", _thousands(F.IS[2025]["finance_income"]), _thousands(F.IS[2024]["finance_income"])],
                ["Profit before tax", _thousands(F.IS[2025]["profit_before_tax"]), _thousands(F.IS[2024]["profit_before_tax"])],
                ["Taxation", f"({_thousands(F.IS[2025]['taxation'])})", f"({_thousands(F.IS[2024]['taxation'])})"],
                ["Profit for the year", _thousands(F.IS[2025]["profit_for_year"]), _thousands(F.IS[2024]["profit_for_year"])],
            ],
            "widths": [56, 22, 22],
            "align": ["LEFT", "RIGHT", "RIGHT"],
        }),
        ("note", "All amounts relate to continuing operations. The notes on pages 19 to 20 form part of these "
                 "financial statements."),
        ("h2", "Earnings per share"),
        ("table", {
            "headers": ["", "2025", "2024"],
            "rows": [
                ["Basic earnings per ordinary share", f"{F.DERIVED['eps_pence_2025']}p", "19.1p"],
                ["Dividends per share (interim and final)", "5.80p", "5.10p"],
            ],
            "widths": [56, 22, 22],
            "align": ["LEFT", "RIGHT", "RIGHT"],
        }),
        ("pagebreak",),
        ("h1", "Consolidated balance sheet"),
        ("p", "As at 31 December 2025"),
        ("table", {
            "headers": ["", "2025", "2024"],
            "rows": [
                ["Non-current assets", "", ""],
                ["Property, plant and equipment", _thousands(F.BS[2025]["ppe"]), _thousands(F.BS[2024]["ppe"])],
                ["Intangible assets", _thousands(F.BS[2025]["intangibles"]), _thousands(F.BS[2024]["intangibles"])],
                ["Right-of-use assets", _thousands(F.BS[2025]["right_of_use"]), _thousands(F.BS[2024]["right_of_use"])],
                ["Current assets", "", ""],
                ["Inventories", _thousands(F.BS[2025]["inventories"]), _thousands(F.BS[2024]["inventories"])],
                ["Trade and other receivables", _thousands(F.BS[2025]["receivables"]), _thousands(F.BS[2024]["receivables"])],
                ["Cash and cash equivalents", _thousands(F.BS[2025]["cash"]), _thousands(F.BS[2024]["cash"])],
                ["Total assets", _thousands(F.BS[2025]["ppe"] + F.BS[2025]["intangibles"] + F.BS[2025]["right_of_use"] + F.BS[2025]["inventories"] + F.BS[2025]["receivables"] + F.BS[2025]["cash"]), _thousands(F.BS[2024]["ppe"] + F.BS[2024]["intangibles"] + F.BS[2024]["right_of_use"] + F.BS[2024]["inventories"] + F.BS[2024]["receivables"] + F.BS[2024]["cash"])],
                ["Current liabilities", "", ""],
                ["Trade and other payables", _thousands(F.BS[2025]["payables"]), _thousands(F.BS[2024]["payables"])],
                ["Lease liabilities", _thousands(F.BS[2025]["lease_liabilities"]), _thousands(F.BS[2024]["lease_liabilities"])],
                ["Borrowings", _thousands(F.BS[2025]["borrowings"]), _thousands(F.BS[2024]["borrowings"])],
                ["Provisions", _thousands(F.BS[2025]["provisions"]), _thousands(F.BS[2024]["provisions"])],
                ["Deferred tax liability", _thousands(F.BS[2025]["deferred_tax_liability"]), _thousands(F.BS[2024]["deferred_tax_liability"])],
                ["Total liabilities", _thousands(F.BS[2025]["payables"] + F.BS[2025]["lease_liabilities"] + F.BS[2025]["borrowings"] + F.BS[2025]["provisions"] + F.BS[2025]["deferred_tax_liability"]), _thousands(F.BS[2024]["payables"] + F.BS[2024]["lease_liabilities"] + F.BS[2024]["borrowings"] + F.BS[2024]["provisions"] + F.BS[2024]["deferred_tax_liability"])],
                ["Net assets", _thousands(F.BS[2025]["share_capital"] + F.BS[2025]["retained_earnings"]), _thousands(F.BS[2024]["share_capital"] + F.BS[2024]["retained_earnings"])],
                ["Equity", "", ""],
                ["Share capital", _thousands(F.BS[2025]["share_capital"]), _thousands(F.BS[2024]["share_capital"])],
                ["Retained earnings", _thousands(F.BS[2025]["retained_earnings"]), _thousands(F.BS[2024]["retained_earnings"])],
                ["Total equity", _thousands(F.BS[2025]["share_capital"] + F.BS[2025]["retained_earnings"]), _thousands(F.BS[2024]["share_capital"] + F.BS[2024]["retained_earnings"])],
            ],
            "widths": [56, 22, 22],
            "align": ["LEFT", "RIGHT", "RIGHT"],
        }),
        ("note", "The financial statements were approved by the board on 12 March 2026 and signed on its behalf "
                 "by Rebecca Thorne, Chief Financial Officer."),
        ("pagebreak",),
        ("h1", "Consolidated cash flow statement"),
        ("p", "For the year ended 31 December 2025"),
        ("table", {
            "headers": ["", "2025", "2024"],
            "rows": [
                ["Net cash from operating activities", _thousands(F.CF[2025]["operating"]), "15,180"],
                ["Purchase of property, plant and equipment", _thousands(F.CF[2025]["capex"]), "(6,940)"],
                ["Dividends paid", _thousands(F.CF[2025]["dividends"]), "(2,030)"],
                ["Repayment of borrowings", _thousands(F.CF[2025]["borrowings"]), "(1,200)"],
                ["Repayment of lease liabilities", _thousands(F.CF[2025]["leases"]), "(2,110)"],
                ["Effect of exchange rate changes", _thousands(F.CF[2025]["fx"]), "40"],
                ["Net increase in cash", _thousands(F.CF[2025]["closing_cash"] - F.CF[2025]["opening_cash"]), "2,940"],
                ["Cash at 1 January", _thousands(F.CF[2025]["opening_cash"]), "6,610"],
                ["Cash at 31 December", _thousands(F.CF[2025]["closing_cash"]), _thousands(F.BS[2024]["cash"])],
            ],
            "widths": [56, 22, 22],
            "align": ["LEFT", "RIGHT", "RIGHT"],
        }),
        ("pagebreak",),
        ("h1", "Notes to the financial statements"),
        ("h2", "1. Basis of preparation"),
        ("p", "These consolidated financial statements have been prepared in accordance with UK adopted "
              "international accounting standards and with the requirements of the Companies Act 2006. They are "
              "presented in pounds sterling, rounded to the nearest thousand, and have been prepared on the "
              "historical cost basis except for derivative financial instruments measured at fair value."),
        ("h2", "2. Accounting policies"),
        ("p", "Revenue is recognised when control of the goods passes to the customer, which is generally on "
              "delivery or, for bill-and-hold arrangements, when the customer obtains legal title and the "
              "group has completed its performance obligations. Where contracts include volume rebates payable "
              "to customers, revenue is reduced by the expected rebate."),
        ("p", "Inventories are stated at the lower of cost and net realisable value. Cost comprises direct "
              "materials, direct labour and an attributable share of production overhead, determined on a "
              "first-in, first-out basis. Provision is made for slow-moving and obsolete items based on "
              "historical usage and expected future demand."),
        ("h2", "3. Revenue by destination"),
        ("p", "Revenue is attributed to the country of destination of the goods. United Kingdom revenue was "
              "\u00a396.2m (2024: \u00a391.6m), Europe \u00a336.9m (2024: \u00a333.2m) and rest of world "
              "\u00a315.5m (2024: \u00a315.0m)."),
        ("h2", "4. Operating profit"),
        ("p", "Operating profit is stated after charging depreciation of \u00a35,700,000 (2024: \u00a35,340,000), "
              "amortisation of \u00a3560,000 (2024: \u00a3520,000), right-of-use asset depreciation of "
              "\u00a3670,000 (2024: \u00a3620,000) and inventories recognised as an expense of \u00a396.5m "
              "(2024: \u00a392.3m). Auditor's remuneration for the audit of the group was \u00a3128,000 "
              "(2024: \u00a3121,000)."),
        ("p", "Supplier rebates of \u00a392,000 were recognised in cost of sales (2024: \u00a378,000). Rebates "
              "are recognised when the contractual threshold has been met and the amount can be measured "
              "reliably."),
        ("h2", "5. Taxation"),
        ("p", "The effective tax rate of 26.8% (2024: 23.5%) exceeds the headline rate principally because of "
              "disallowed expenditure and the phased withdrawal of the super-deduction. Deferred tax of "
              "\u00a3340,000 was recognised in the year, reflecting accelerated capital allowances."),
        ("h2", "6. Employees"),
        ("p", "The average number of persons employed by the group during the year was 1,226 (2024: 1,171), of "
              "whom 812 were engaged in production, 214 in distribution and 200 in administration and sales. "
              "Staff costs were \u00a354.3m (2024: \u00a351.0m)."),
        ("h2", "7. Dividends"),
        ("p", "Dividends paid during the year totalled \u00a32,200,000, comprising the 2024 final dividend of "
              "2.80p per share (\u00a31,120,000) and the 2025 interim dividend of 2.70p per share "
              "(\u00a31,080,000)."),
        ("h2", "8. Borrowings"),
        ("p", "Borrowings comprise amounts drawn under a \u00a340.0m revolving credit facility with Northbank "
              "Commercial plc, maturing 31 March 2029. The facility was refinanced on 18 March 2025. Interest "
              "is payable at a margin over SONIA, with a commitment fee on the undrawn balance."),
        ("h2", "9. Capital commitments"),
        ("p", "At 31 December 2025 the group had contracted capital commitments of \u00a31.9m (2024: "
              "\u00a31.2m), principally in respect of the second phase of the machining cell replacement."),
        ("h2", "10. Related party transactions"),
        ("p", "There were no transactions with related parties other than remuneration of key management "
              "personnel, which totalled \u00a32.1m (2024: \u00a31.9m). No director had a material interest in "
              "any contract with the group during the year."),
        ("h2", "11. Contingent liabilities"),
        ("p", "The group is defendant in a claim relating to a seal failure at a customer site in 2024. The "
              "claim is for \u00a30.6m plus costs and is being defended. The directors consider, based on "
              "legal advice, that the likelihood of an outflow is less than probable and accordingly no "
              "provision has been recognised."),
        ("h2", "12. Post balance sheet events"),
        ("p", "The events described in the directors' report have been considered. Neither the storm damage at "
              "Sheffield nor the progress of the Tarnwell negotiations requires adjustment to the carrying "
              "amounts recognised at 31 December 2025."),
    ],
}
