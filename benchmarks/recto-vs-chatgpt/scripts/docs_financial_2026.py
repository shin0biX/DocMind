"""FY2026 Annual Report content for the benchmark corpus."""

from __future__ import annotations

import facts as F

C = F.COMPANY
P = F.PEOPLE


def k(n: int) -> str:
    return f"{n:,}"


DOCUMENT = {
    "filename": "FY2026_Annual_Report.pdf",
    "kind": "pdf",
    "title": "Annual Report and Accounts 2026",
    "blocks": [
        ("cover", {
            "company": C["legal_name"],
            "doc_type": "Annual Report and Accounts",
            "year": "For the year ended 31 December 2026",
            "meta": [
                ("Company number", C["company_number"]),
                ("Registered office", C["registered_office"]),
                ("Auditor", f"{P['auditor']}, {P['auditor_location']}"),
                ("Approved by the board", "11 March 2027"),
            ],
            "footnote": "Kestrelvale Manufacturing Ltd is a private company limited by shares incorporated in "
                        "England and Wales.",
        }),
        ("pagebreak",),
        ("h1", "Contents"),
        ("table", {
            "headers": ["Section", "Page"],
            "rows": [
                ["Chair's statement", "3"],
                ["Chief Executive's review", "4"],
                ["Operating review", "5"],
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
                ["Appendix: revenue and gross profit by product family", "22"],
            ],
            "widths": [120, 20],
            "align": ["LEFT", "RIGHT"],
        }),
        ("pagebreak",),
        ("h1", "Chair's statement"),
        ("p", "2026 was a year of consolidation. Revenue rose 5.1% to \u00a3156.2m, but operating profit fell "
              "to \u00a313.6m (2025: \u00a314.4m) as the group absorbed a weaker product mix in the second half "
              "and the cost of remediating procurement controls. Profit for the year was \u00a38.8m."),
        ("p", "The board is not satisfied with a year in which revenue grew faster than profit. Gross margin "
              "declined 93 basis points to 34.2%, driven by a higher proportion of distribution revenue, "
              "competitive pressure in Industrial Coatings and unrecovered freight surcharges in the first "
              "quarter. Management actions taken in the second half, including the 4.0% price reduction "
              "negotiated with our principal polymer supplier, will benefit 2027 rather than 2026."),
        ("p", "Governance improved materially. The revised supplier agreement with Tarnwell Polymers Ltd, signed "
              "on 18 June 2026, materially strengthens our position: it extends the term to 2031, raises the "
              "liability cap, introduces tiered volume rebates and adds explicit audit and compliance rights. "
              "The internal audit programme completed its first full cycle under the revised procurement "
              "policy, and all eight findings have named owners and dates."),
        ("p", "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the "
              "year of 7.20p. This is the fourth consecutive year of dividend growth. The board has also "
              "approved a \u00a34.2m investment in a third annealing furnace at Sheffield, which will remove a "
              "bottleneck in valve-body production from the second half of 2027."),
        ("p", "I would like to record the board's thanks to our 1,254 colleagues for their work during the year, "
              "and to our customers and suppliers for their continued confidence."),
        ("p", f"{P['chair']}\nChair\n11 March 2027"),
        ("pagebreak",),
        ("h1", "Chief Executive's review"),
        ("p", "Our commercial position is stronger than our financial results suggest. Order intake grew 8.7% and "
              "the closing order book reached \u00a346.9m. The profit outcome reflects timing and mix rather "
              "than a loss of competitiveness, but I do not want to use that as an excuse: we were slow to "
              "reprice in Industrial Coatings and we carried too much inventory for too long."),
        ("h2", "Operational delivery"),
        ("bullets", [
            "Released the KV-440X valve to series production in September 2026; early orders total \u00a32.3m.",
            "Reduced inventory to \u00a318.9m, or 67 days of cost of sales, against 65 days in 2025; the target "
            "of 60 days was not met because of a deliberate build of FFKM seals ahead of a supplier shutdown.",
            "Improved receivable days from 70 to 55 following the distributor settlement programme.",
            "Achieved on-time delivery of 94.9% for the year, still below the 96% target and below the "
            "contractual threshold applied to critical suppliers.",
            "Completed the procurement remediation programme in September 2026; three of the eight internal "
            "audit findings were closed by the year end.",
        ]),
        ("h2", "What changed in procurement"),
        ("p", "The revised Tarnwell agreement is the most significant commercial change of the year. It reduces "
              "schedule prices by 4.0% from 1 August 2026, converts the flat rebate into tiers of 1.0% to 2.0% "
              "above \u00a315.0m of annual spend, extends the term to 28 February 2031 and raises the liability "
              "cap from \u00a3250,000 to \u00a7750,000."),
        ("p", "The agreement also changes termination for convenience from 90 days to 180 days, with an early "
              "termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under "
              "Incoterms 2020."),
        ("p", f"{P['ceo']}\nChief Executive Officer\n11 March 2027"),
        ("pagebreak",),
        ("h1", "Operating review"),
        ("p", "Group revenue of \u00a3156.2m comprised \u00a398.4m in the United Kingdom, \u00a339.2m in Europe "
              "and \u00a318.6m in the rest of the world. European growth of 6.2% was achieved despite port "
              "congestion between May and July, which delayed inbound polymer shipments by up to three weeks "
              "and forced the group to air-freight \u00a30.9m of components at a premium of \u00a30.3m."),
        ("h2", "Manufacturing"),
        ("p", "Plant utilisation was 81% (2025: 78%). The Sheffield site completed 214,000 machining hours, and "
              "scrap fell to 2.6% of material issued. The January 2026 storm interruption cost \u00a30.4m, of "
              "which \u00a30.31m was recovered from insurers in November 2026. Energy costs rose \u00a30.2m "
              "after the fixed-price contract ended in April 2026."),
        ("h2", "Distribution"),
        ("p", "The Leeds distribution centre handled 45,600 order lines, up 10.7%. Stock accuracy was 98.6%. "
              "The site operated at 88% of its designed pick capacity in December, which contributed to the "
              "miss on on-time delivery in the fourth quarter."),
        ("h2", "Product development"),
        ("p", "Development expenditure of \u00a32.4m (2025: \u00a31.9m) was charged to administrative expenses. "
              "The KV-440X entered series production in September 2026 following a 14-month programme. The "
              "KV-440 baseline remains in production for legacy spares and for customers whose systems are "
              "approved only against the lower pressure rating."),
        ("h2", "People"),
        ("p", "Closing headcount was 1,254 (2025: 1,238). Average headcount for the nine months to September "
              "2026 was 1,248. Voluntary attrition rose to 13.1%, reflecting competition for CNC setters in "
              "South Yorkshire."),
        ("pagebreak",),
        ("h1", "Financial review"),
        ("p", "Revenue increased 5.1% to \u00a3156.2m. Cost of sales rose 6.6% to \u00a3102.9m, reflecting "
              "volume growth, the mix shift towards distribution and higher freight costs. Gross profit was "
              "\u00a353.4m, a margin of 34.2% (2025: 35.1%)."),
        ("table", {
            "caption": "Summary income statement (\u00a3000)",
            "headers": ["", "2026", "2025", "Change"],
            "rows": [
                ["Revenue", k(F.IS[2026]["revenue"]), k(F.IS[2025]["revenue"]), "+5.1%"],
                ["Cost of sales", f"({k(F.IS[2026]['cost_of_sales'])})", f"({k(F.IS[2025]['cost_of_sales'])})", "+6.6%"],
                ["Gross profit", k(F.IS[2026]["gross_profit"]), k(F.IS[2025]["gross_profit"]), "+2.3%"],
                ["Distribution costs", f"({k(F.IS[2026]['distribution_costs'])})", f"({k(F.IS[2025]['distribution_costs'])})", "+4.9%"],
                ["Administrative expenses", f"({k(F.IS[2026]['admin_expenses'])})", f"({k(F.IS[2025]['admin_expenses'])})", "+5.4%"],
                ["Operating profit", k(F.IS[2026]["operating_profit"]), k(F.IS[2025]["operating_profit"]), "\u20135.2%"],
                ["Profit before tax", k(F.IS[2026]["profit_before_tax"]), k(F.IS[2025]["profit_before_tax"]), "\u20130.8%"],
                ["Profit for the year", k(F.IS[2026]["profit_for_year"]), k(F.IS[2025]["profit_for_year"]), "+1.7%"],
            ],
            "widths": [46, 18, 18, 18],
            "align": ["LEFT", "RIGHT", "RIGHT", "RIGHT"],
        }),
        ("p", "Administrative expenses include \u00a30.7m of one-off costs relating to the procurement "
              "remediation programme (\u00a30.4m) and the internal audit follow-up (\u00a30.3m). Excluding "
              "those items, administrative expenses grew 4.2%."),
        ("p", "Net finance costs fell to \u00a31.8m (2025: \u00a32.5m) as borrowings reduced by \u00a36.0m and "
              "the group benefited from a full year at the refinanced margin. The effective tax rate was 25.0% "
              "(2025: 26.8%)."),
        ("h2", "Cash flow and funding"),
        ("p", "Operating cash flow was \u00a321.5m (2025: \u00a317.6m), reflecting tighter receivables "
              "collection and a smaller working capital outflow. Capital expenditure of \u00a39.3m included the "
              "KV-440X tooling, the Leeds automation project and the ERP completion. Net debt reduced to "
              "\u00a320.9m (2025: \u00a327.5m)."),
        ("p", "At 31 December 2026 the group had a \u00a340.0m committed facility maturing 31 March 2029, of "
              "which \u00a316.0m was undrawn. Covenants were tested and met throughout the year, with headroom of 1.4 "
              "times on the net debt to EBITDA covenant at the year end."),
        ("pagebreak",),
        ("h1", "Segmental analysis"),
        ("table", {
            "caption": "Operating segments (\u00a3000)",
            "headers": ["Segment", "Revenue 2026", "Revenue 2025", "Profit 2026", "Profit 2025"],
            "rows": [
                ["Fluid Handling", k(F.SEGMENTS[2026]["Fluid Handling"]["revenue"]), k(F.SEGMENTS[2026]["Fluid Handling"]["revenue_prior"]), k(F.SEGMENTS[2026]["Fluid Handling"]["profit"]), k(F.SEGMENTS[2026]["Fluid Handling"]["profit_prior"])],
                ["Precision Seals", k(F.SEGMENTS[2026]["Precision Seals"]["revenue"]), k(F.SEGMENTS[2026]["Precision Seals"]["revenue_prior"]), k(F.SEGMENTS[2026]["Precision Seals"]["profit"]), k(F.SEGMENTS[2026]["Precision Seals"]["profit_prior"])],
                ["Distribution & Service", k(F.SEGMENTS[2026]["Distribution & Service"]["revenue"]), k(F.SEGMENTS[2026]["Distribution & Service"]["revenue_prior"]), k(F.SEGMENTS[2026]["Distribution & Service"]["profit"]), k(F.SEGMENTS[2026]["Distribution & Service"]["profit_prior"])],
                ["Industrial Coatings", k(F.SEGMENTS[2026]["Industrial Coatings"]["revenue"]), k(F.SEGMENTS[2026]["Industrial Coatings"]["revenue_prior"]), k(F.SEGMENTS[2026]["Industrial Coatings"]["profit"]), k(F.SEGMENTS[2026]["Industrial Coatings"]["profit_prior"])],
                ["Central costs", "\u2014", "\u2014", f"({k(F.CENTRAL_COSTS[2026])})", f"({k(F.CENTRAL_COSTS[2025])})"],
                ["Total", k(F.IS[2026]["revenue"]), k(F.IS[2025]["revenue"]), k(F.IS[2026]["operating_profit"]), k(F.IS[2025]["operating_profit"])],
            ],
            "widths": [34, 16, 16, 16, 16],
            "align": ["LEFT", "RIGHT", "RIGHT", "RIGHT", "RIGHT"],
        }),
        ("p", "Fluid Handling revenue grew 5.1% with profit broadly flat as the segment absorbed higher "
              "stainless steel costs. Precision Seals grew 3.5% but segment profit fell 9.7% because the "
              "KV-440X launch costs and lower-margin FKM substitution were borne in this segment. Distribution "
              "& Service grew 7.4%, its fourth consecutive year of growth. Industrial Coatings grew 6.1% but "
              "lost 84 basis points of segment margin on unrecovered freight and a competitive tender in "
              "Germany."),
        ("pagebreak",),
        ("h1", "Key performance indicators"),
        ("table", {
            "headers": ["Measure", "2026", "2025", "Target"],
            "rows": [
                ["Revenue growth", "5.1%", "6.3%", "5.0%+"],
                ["Gross margin", "34.2%", "35.1%", "34.0%+"],
                ["Operating margin", "8.7%", "9.7%", "9.5%+"],
                ["Return on capital employed", "11.8%", "12.9%", "12.0%+"],
                ["On-time delivery", "94.9%", "94.6%", "96.0%"],
                ["Customer defects (PPM)", "243", "268", "\u2264 250"],
                ["Inventory days", "67", "65", "55\u201360"],
                ["Receivable days", "55", "70", "60\u201370"],
                ["Reportable accidents", "2", "3", "0"],
                ["Supplier spend under contract", "94.1%", "88.7%", "95.0%"],
            ],
            "widths": [46, 18, 18, 18],
            "align": ["LEFT", "RIGHT", "RIGHT", "RIGHT"],
        }),
        ("p", "Customer defects improved to 243 PPM, the first year below the 250 PPM contractual ceiling. "
              "Inventory days and on-time delivery again missed target. Supplier spend under contract improved "
              "materially following the contract register remediation and now covers 94.1% of addressable "
              "spend."),
        ("pagebreak",),
        ("h1", "Principal risks and uncertainties"),
        ("risk", {
            "id": "1",
            "title": "Supplier concentration",
            "body": "Tarnwell Polymers Ltd supplied 17.4% of the group's cost of sales in 2026. The revised "
                    "agreement to 2031 reduces contractual uncertainty but does not remove operational "
                    "dependence. Dual-tooling now covers 61% of critical seal part numbers (2025: 38%).",
        }),
        ("risk", {
            "id": "2",
            "title": "Input price volatility",
            "body": "Stainless steel prices rose 9% during 2026. Surcharge recovery lagged by one quarter in "
                    "Industrial Coatings. A 10% movement in stainless steel prices would affect cost of sales "
                    "by approximately \u00a32.8m.",
        }),
        ("risk", {
            "id": "3",
            "title": "Customer concentration and framework timing",
            "body": "No single customer represented more than 9% of revenue. The ten largest customers "
                    "accounted for 33%. Revenue remains sensitive to the timing of regulated capital "
                    "programmes.",
        }),
        ("risk", {
            "id": "4",
            "title": "Product quality and liability",
            "body": "The group carries product liability insurance of \u00a310m per occurrence (2025: \u00a310m). "
                    "The liability cap in the revised Tarnwell agreement is \u00a3750,000, which the board "
                    "considers proportionate to the risk retained.",
        }),
        ("risk", {
            "id": "5",
            "title": "Cyber and information security",
            "body": "The ERP programme completed in 2026. Penetration testing identified two medium-severity "
                    "issues, both remediated before the year end.",
        }),
        ("risk", {
            "id": "6",
            "title": "Regulatory and compliance",
            "body": "Eleven suppliers had not published a modern slavery statement at the time of the internal "
                    "audit. The group has written to all of them and suspended new awards pending evidence.",
        }),
        ("risk", {
            "id": "7",
            "title": "Contract and commercial governance",
            "body": "The internal audit report for the period to 30 September 2026 raised eight findings, "
                    "including two high-severity matters. All have owners and remediation dates; three were "
                    "closed by 31 December 2026.",
        }),
        ("pagebreak",),
        ("h1", "Going concern and viability"),
        ("p", "The directors have a reasonable expectation that the group has adequate resources to continue in "
              "operational existence for the foreseeable future and have therefore adopted the going concern "
              "basis. In reaching this conclusion the directors considered the 2027 budget, the \u00a316.0m "
              "undrawn element of the facility, and a severe but plausible downside assuming a 15% revenue "
              "decline. Under that scenario net debt to EBITDA peaks at 2.3 times against a covenant of 2.75 "
              "times and liquidity remains above \u00a32.1m."),
        ("p", "The viability assessment covers the five years to 31 December 2031. The principal assumptions are "
              "that the facility is refinanced before March 2029 and that the Tarnwell agreement operates as "
              "signed. Neither assumption is guaranteed."),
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
            ],
            "widths": [34, 44, 20],
            "align": ["LEFT", "LEFT", "RIGHT"],
        }),
        ("p", "The board met nine times in 2026. The Audit Committee met five times. Its agenda included the "
              "internal audit findings on procurement, the revision of the supplier agreement, and the "
              "impairment review of the ERP intangible. The committee reviewed the external auditor's "
              "independence and recommended reappointment."),
        ("p", "The board considers that the revised procurement policy (PRO-PR-004 version 4.2, effective "
              "1 January 2026) provides an appropriate control framework. Where the group departed from that "
              "framework, the departures are recorded in the internal audit report and in the exception "
              "register maintained by the Head of Procurement."),
        ("pagebreak",),
        ("h1", "Directors' report"),
        ("h2", "Dividends"),
        ("p", "An interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (\u00a31,240,000). "
              "The directors recommend a final dividend of 4.10p per ordinary share (\u00a31,640,000), payable "
              "on 28 May 2027. Total dividends in respect of the year would be 7.20p (2025: 5.80p)."),
        ("h2", "Employees"),
        ("p", "The average number of employees during the year was 1,247. Closing headcount was 1,254, of whom "
              "836 were engaged in production and 418 in distribution, sales and administration. Staff costs "
              "were \u00a357.8m (2025: \u00a354.3m)."),
        ("h2", "Supplier payment policy"),
        ("p", "The average number of days taken to pay supplier invoices was 57 days (2025: 58 days). Standard "
              "terms remain 45 days for polymer suppliers and 60 days for metals. No supplier was placed on "
              "stop during the year."),
        ("h2", "Post balance sheet events"),
        ("p", "On 19 January 2027 the group agreed a supplemental letter with Tarnwell Polymers Ltd confirming "
              "that the first price review under the revised agreement, due on 1 January 2027, results in no "
              "change to schedule prices because CPI movement was below the 1.0% threshold."),
        ("p", "No other events requiring disclosure occurred between the balance sheet date and the date of "
              "approval of these financial statements."),
        ("pagebreak",),
        ("h1", "Statement of directors' responsibilities"),
        ("p", "The directors are responsible for preparing the Annual Report and the financial statements in "
              "accordance with applicable law and regulations. They are also responsible for safeguarding the "
              "assets of the group and for taking reasonable steps for the prevention and detection of fraud "
              "and other irregularities."),
        ("p", "Each director confirms that, so far as they are aware, there is no relevant audit information of "
              "which the auditor is unaware, and that they have taken all the steps they ought to have taken to "
              "make themselves aware of any relevant audit information and to establish that the auditor is "
              "aware of it."),
        ("pagebreak",),
        ("h1", "Independent auditor's report to the members of Kestrelvale Manufacturing Ltd"),
        ("h2", "Opinion"),
        ("p", "We have audited the financial statements of Kestrelvale Manufacturing Ltd for the year ended "
              "31 December 2026. In our opinion the financial statements give a true and fair view of the state "
              "of the group's affairs as at 31 December 2026 and of the group's profit for the year then ended, "
              "and have been properly prepared in accordance with UK adopted international accounting "
              "standards and the Companies Act 2006."),
        ("h2", "Key audit matters"),
        ("p", "Recognition and measurement of the supplier rebate. The revised agreement with Tarnwell Polymers "
              "Ltd introduces tiered rebates of 1.0% to 2.0% above \u00a315.0m of annual invoiced value. The "
              "group recognised \u00a3179,400 in cost of sales for the year. Judgement arises because the "
              "rebate is settled after the year end and the tier is determined by invoiced value including "
              "the post-year-end true-up. Our procedures included recalculating the entitlement from the "
              "invoiced value, agreeing the tier to clause 8 of the revised agreement, and confirming the "
              "receivable with the supplier after the year end."),
        ("p", "Valuation of inventories. Inventories of \u00a318.9m include \u00a32.1m relating to the KV-440 "
              "baseline, which is being superseded for new installations. We challenged the net realisable "
              "value assessment against post-year-end orders and found the carrying value supportable."),
        ("h2", "Conclusions relating to going concern"),
        ("p", "In auditing the financial statements, we have concluded that the directors' use of the going "
              "concern basis of accounting is appropriate. Based on the work we have performed, we have not "
              "identified any material uncertainties relating to events or conditions that may cast significant "
              "doubt on the group's ability to continue as a going concern for a period of at least twelve "
              "months from the date of approval of these financial statements."),
        ("p", f"{P['auditor']}\nChartered Accountants and Statutory Auditor\n{P['auditor_location']}, "
              f"United Kingdom\n11 March 2027"),
        ("pagebreak",),
        ("h1", "Consolidated income statement"),
        ("p", "For the year ended 31 December 2026"),
        ("table", {
            "headers": ["", "2026", "2025"],
            "rows": [
                ["Revenue", k(F.IS[2026]["revenue"]), k(F.IS[2025]["revenue"])],
                ["Cost of sales", f"({k(F.IS[2026]['cost_of_sales'])})", f"({k(F.IS[2025]['cost_of_sales'])})"],
                ["Gross profit", k(F.IS[2026]["gross_profit"]), k(F.IS[2025]["gross_profit"])],
                ["Distribution costs", f"({k(F.IS[2026]['distribution_costs'])})", f"({k(F.IS[2025]['distribution_costs'])})"],
                ["Administrative expenses", f"({k(F.IS[2026]['admin_expenses'])})", f"({k(F.IS[2025]['admin_expenses'])})"],
                ["Operating profit", k(F.IS[2026]["operating_profit"]), k(F.IS[2025]["operating_profit"])],
                ["Finance costs", f"({k(F.IS[2026]['finance_costs'])})", f"({k(F.IS[2025]['finance_costs'])})"],
                ["Finance income", k(F.IS[2026]["finance_income"]), k(F.IS[2025]["finance_income"])],
                ["Profit before tax", k(F.IS[2026]["profit_before_tax"]), k(F.IS[2025]["profit_before_tax"])],
                ["Taxation", f"({k(F.IS[2026]['taxation'])})", f"({k(F.IS[2025]['taxation'])})"],
                ["Profit for the year", k(F.IS[2026]["profit_for_year"]), k(F.IS[2025]["profit_for_year"])],
            ],
            "widths": [56, 22, 22],
            "align": ["LEFT", "RIGHT", "RIGHT"],
        }),
        ("table", {
            "headers": ["", "2026", "2025"],
            "rows": [
                ["Basic earnings per ordinary share", f"{F.DERIVED['eps_pence_2026']}p", f"{F.DERIVED['eps_pence_2025']}p"],
                ["Dividends per share (interim and final)", "7.20p", "5.80p"],
            ],
            "widths": [56, 22, 22],
            "align": ["LEFT", "RIGHT", "RIGHT"],
        }),
        ("pagebreak",),
        ("h1", "Consolidated balance sheet"),
        ("p", "As at 31 December 2026"),
        ("table", {
            "headers": ["", "2026", "2025"],
            "rows": [
                ["Property, plant and equipment", k(F.BS[2026]["ppe"]), k(F.BS[2025]["ppe"])],
                ["Intangible assets", k(F.BS[2026]["intangibles"]), k(F.BS[2025]["intangibles"])],
                ["Right-of-use assets", k(F.BS[2026]["right_of_use"]), k(F.BS[2025]["right_of_use"])],
                ["Inventories", k(F.BS[2026]["inventories"]), k(F.BS[2025]["inventories"])],
                ["Trade and other receivables", k(F.BS[2026]["receivables"]), k(F.BS[2025]["receivables"])],
                ["Cash and cash equivalents", k(F.BS[2026]["cash"]), k(F.BS[2025]["cash"])],
                ["Total assets", k(F.BS[2026]["ppe"] + F.BS[2026]["intangibles"] + F.BS[2026]["right_of_use"] + F.BS[2026]["inventories"] + F.BS[2026]["receivables"] + F.BS[2026]["cash"]), k(F.BS[2025]["ppe"] + F.BS[2025]["intangibles"] + F.BS[2025]["right_of_use"] + F.BS[2025]["inventories"] + F.BS[2025]["receivables"] + F.BS[2025]["cash"])],
                ["Trade and other payables", k(F.BS[2026]["payables"]), k(F.BS[2025]["payables"])],
                ["Lease liabilities", k(F.BS[2026]["lease_liabilities"]), k(F.BS[2025]["lease_liabilities"])],
                ["Borrowings", k(F.BS[2026]["borrowings"]), k(F.BS[2025]["borrowings"])],
                ["Provisions", k(F.BS[2026]["provisions"]), k(F.BS[2025]["provisions"])],
                ["Deferred tax liability", k(F.BS[2026]["deferred_tax_liability"]), k(F.BS[2025]["deferred_tax_liability"])],
                ["Total liabilities", k(F.BS[2026]["payables"] + F.BS[2026]["lease_liabilities"] + F.BS[2026]["borrowings"] + F.BS[2026]["provisions"] + F.BS[2026]["deferred_tax_liability"]), k(F.BS[2025]["payables"] + F.BS[2025]["lease_liabilities"] + F.BS[2025]["borrowings"] + F.BS[2025]["provisions"] + F.BS[2025]["deferred_tax_liability"])],
                ["Net assets", k(F.BS[2026]["share_capital"] + F.BS[2026]["retained_earnings"]), k(F.BS[2025]["share_capital"] + F.BS[2025]["retained_earnings"])],
                ["Share capital", k(F.BS[2026]["share_capital"]), k(F.BS[2025]["share_capital"])],
                ["Retained earnings", k(F.BS[2026]["retained_earnings"]), k(F.BS[2025]["retained_earnings"])],
                ["Total equity", k(F.BS[2026]["share_capital"] + F.BS[2026]["retained_earnings"]), k(F.BS[2025]["share_capital"] + F.BS[2025]["retained_earnings"])],
            ],
            "widths": [56, 22, 22],
            "align": ["LEFT", "RIGHT", "RIGHT"],
        }),
        ("pagebreak",),
        ("h1", "Consolidated cash flow statement"),
        ("p", "For the year ended 31 December 2026"),
        ("table", {
            "headers": ["", "2026", "2025"],
            "rows": [
                ["Net cash from operating activities", k(F.CF[2026]["operating"]), k(F.CF[2025]["operating"])],
                ["Purchase of property, plant and equipment", k(F.CF[2026]["capex"]), k(F.CF[2025]["capex"])],
                ["Dividends paid", k(F.CF[2026]["dividends"]), k(F.CF[2025]["dividends"])],
                ["Repayment of borrowings", k(F.CF[2026]["borrowings"]), k(F.CF[2025]["borrowings"])],
                ["Repayment of lease liabilities", k(F.CF[2026]["leases"]), k(F.CF[2025]["leases"])],
                ["Effect of exchange rate changes", k(F.CF[2026]["fx"]), k(F.CF[2025]["fx"])],
                ["Net increase in cash", k(F.CF[2026]["closing_cash"] - F.CF[2026]["opening_cash"]), k(F.CF[2025]["closing_cash"] - F.CF[2025]["opening_cash"])],
                ["Cash at 1 January", k(F.CF[2026]["opening_cash"]), k(F.CF[2025]["opening_cash"])],
                ["Cash at 31 December", k(F.CF[2026]["closing_cash"]), k(F.CF[2025]["closing_cash"])],
            ],
            "widths": [56, 22, 22],
            "align": ["LEFT", "RIGHT", "RIGHT"],
        }),
        ("pagebreak",),
        ("h1", "Notes to the financial statements"),
        ("h2", "1. Basis of preparation"),
        ("p", "These consolidated financial statements have been prepared in accordance with UK adopted "
              "international accounting standards and the Companies Act 2006. The presentational currency is "
              "sterling and amounts are rounded to the nearest thousand."),
        ("h2", "2. Revenue"),
        ("p", "Revenue is recognised when control passes to the customer. United Kingdom revenue was "
              "\u00a398.4m (2025: \u00a396.2m), Europe \u00a339.2m (2025: \u00a336.9m) and rest of world "
              "\u00a318.6m (2025: \u00a315.5m). No single customer represented more than 9% of revenue "
              "(2025: 10%)."),
        ("h2", "3. Operating profit"),
        ("p", "Operating profit is stated after charging depreciation of \u00a36,180,000 (2025: "
              "\u00a35,700,000), amortisation of \u00a3620,000 (2025: \u00a3560,000), right-of-use asset "
              "depreciation of \u00a3620,000 (2025: \u00a3670,000) and auditor's remuneration of \u00a3134,000 "
              "(2025: \u00a3128,000)."),
        ("h2", "4. Supplier rebates"),
        ("p", "Supplier rebates of \u00a3179,400 were recognised in cost of sales in 2026 (2025: \u00a392,000), "
              "all relating to Tarnwell Polymers Ltd. The rebate is calculated at 1.0% of annual invoiced "
              "value above \u00a315.0m and is receivable within 60 days of the year end."),
        ("h2", "5. Taxation"),
        ("p", "The effective tax rate was 25.0% (2025: 26.8%). The reduction reflects the full-year effect of "
              "the increased capital allowances claim on the machining investment and a \u00a30.2m deferred tax "
              "credit on the ERP intangible."),
        ("h2", "6. Employees"),
        ("p", "Average monthly employees numbered 1,247 (2025: 1,226). Staff costs were \u00a357.8m (2025: "
              "\u00a354.3m), including social security costs of \u00a35.6m and pension contributions of "
              "\u00a32.4m."),
        ("h2", "7. Dividends"),
        ("p", "Dividends paid during the year were \u00a32,480,000, comprising the 2025 final dividend of 3.10p "
              "(\u00a31,240,000) and the 2026 interim dividend of 3.10p (\u00a31,240,000)."),
        ("h2", "8. Borrowings"),
        ("p", "Borrowings comprise \u00a324.0m drawn under the \u00a340.0m revolving credit facility with "
              "Northbank Commercial plc, maturing 31 March 2029. Interest is charged at a margin over SONIA."),
        ("h2", "9. Capital commitments"),
        ("p", "Contracted capital commitments at 31 December 2026 were \u00a34.2m, relating to the third "
              "annealing furnace approved by the board in November 2026."),
        ("h2", "10. Contingent liabilities"),
        ("p", "The 2024 seal failure claim was settled in July 2026 for \u00a30.35m, which was within the "
              "provision carried at 31 December 2025. No other material claims are outstanding."),
        ("h2", "11. Related party transactions"),
        ("p", "Key management remuneration was \u00a32.3m (2025: \u00a32.1m). There were no other related party "
              "transactions."),
        ("h2", "12. Share capital"),
        ("p", "The company has 40,000,000 ordinary shares of \u00a30.10 each in issue at 31 December 2026 "
              "(2025: 40,000,000). No shares were issued, bought back or cancelled during the year."),
        ("h1", "Appendix: revenue and gross profit by product family"),
        ("p", "The following analysis is provided voluntarily and is not part of the audited financial "
              "statements. Product families are reported internally by the commercial team."),
        ("table", {
            "caption": "Revenue and gross profit by product family, 2026 (\u00a3000) \u2014 continued overleaf",
            "headers": ["Product family", "Segment", "Revenue", "Gross profit", "Margin"],
            "rows": [
                ["KV-440 valve body, 25 mm", "Fluid Handling", "14,260", "4,960", "34.8%"],
                ["KV-440 valve body, 32 mm", "Fluid Handling", "11,840", "4,180", "35.3%"],
                ["KV-440 valve body, 40 mm", "Fluid Handling", "9,620", "3,540", "36.8%"],
                ["KV-440 valve body, 50 mm", "Fluid Handling", "7,410", "2,900", "39.1%"],
                ["KV-440X valve body, 40 mm", "Fluid Handling", "3,180", "1,120", "35.2%"],
                ["FH-90 manifold assemblies", "Fluid Handling", "18,940", "6,520", "34.4%"],
                ["FH-120 manifold assemblies", "Fluid Handling", "6,720", "2,420", "36.0%"],
                ["Actuator and control packs", "Fluid Handling", "2,920", "910", "31.2%"],
                ["PS-220 seal kits (FKM)", "Precision Seals", "12,480", "4,890", "39.2%"],
                ["PS-220 seal kits (FFKM)", "Precision Seals", "9,360", "3,940", "42.1%"],
                ["PS-310 cartridge seals", "Precision Seals", "7,240", "2,800", "38.7%"],
                ["O-ring sets, metric", "Precision Seals", "5,180", "1,700", "32.8%"],
                ["Custom moulded seals", "Precision Seals", "6,100", "2,140", "35.1%"],
                ["Gasket and jointing range", "Precision Seals", "900", "250", "27.8%"],
            ],
            "widths": [46, 26, 16, 16, 12],
            "align": ["LEFT", "LEFT", "RIGHT", "RIGHT", "RIGHT"],
        }),
        ("pagebreak",),
        ("table", {
            "caption": "Revenue and gross profit by product family, 2026 (\u00a3000) \u2014 continued",
            "headers": ["Product family", "Segment", "Revenue", "Gross profit", "Margin"],
            "rows": [
                ["Service contracts", "Distribution & Service", "11,240", "3,960", "35.2%"],
                ["Spare parts distribution", "Distribution & Service", "8,910", "2,340", "26.3%"],
                ["Third-party product resale", "Distribution & Service", "4,180", "810", "19.4%"],
                ["Calibration and testing", "Distribution & Service", "2,080", "760", "36.5%"],
                ["Zylex 300 coatings", "Industrial Coatings", "6,940", "1,510", "21.8%"],
                ["Zylex 500 coatings", "Industrial Coatings", "4,260", "1,190", "27.9%"],
                ["Contract coating services", "Industrial Coatings", "2,480", "520", "21.0%"],
                ["Total", "", "156,240", "53,360", "34.2%"],
            ],
            "widths": [46, 26, 16, 16, 12],
            "align": ["LEFT", "LEFT", "RIGHT", "RIGHT", "RIGHT"],
        }),
        ("p", "The fourteen product families on the previous page total \u00a3116,150,000 of revenue and "
              "\u00a342,270,000 of gross profit. The seven families above total \u00a340,090,000 and "
              "\u00a311,090,000 respectively. Margin percentages are calculated on unrounded values."),
    ],
}
