# Recto Benchmark Raw Responses (M12)

- **Executed UTC:** 2026-12-08T12:09:47.279490+00:00 -> 2026-12-08T13:51:26.649091+00:00
- **Commit:** `f36ac13` (`f36ac13082f3a1e9391fb935cda9fe36728bd4b2`)
- **Stack:** `https://localhost:58443` (`production` | LLM `opencode-go/iceman-contributor-free` | Embed `local` | Reranker `none` | Verify `hybrid`)

## Arm 1: Shared Conversation (Primary — Matching ChatGPT Plus Arm)

### Q01 (direct_factual · easy)

- **Status:** `not_answerable` | **Fully Grounded:** `False` | **Abstained:** `True` | **Error:** `False`
- **Latency (ms):** total `4667.11` (server `4632`) | ret `63.08` | gen `0.0` | ver `0.0`
- **Tokens & Cost:** gen `0/0` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `0/0` (`$0.0` `not_applicable`) | ledger delta `0`

**Submitted Prompt:**
```text
Which audit firm signed the FY2026 financial statements, and on what date did the board approve those statements?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
NOT FOUND IN THIS DOCUMENT
```

### Q02 (direct_factual · easy)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `97884.2` (server `97714`) | ret `4809.99` | gen `59729.71` | ver `18526.0`
- **Tokens & Cost:** gen `5452/897` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `4430/417` (`$0.0` `known_free_tier`) | ledger delta `11469`

**Submitted Prompt:**
```text
What are the maximum allowable working pressure and the full temperature range of the KV-440X?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 40 bar; −30 to 150 °C

- **[c1] Maximum allowable working pressure (KV-440X):** The maximum allowable working pressure (MAWP) for the KV-440X is 40 bar at 20 °C (derated by temperature). [1] Product Technical Specifications (page 3, section 5.1) states: "The maximum allowable working pressure (MAWP) is 25 bar for the KV-440 and 40 bar for the KV-440X at 20 °C, derated as set out below." [1] The same page's derating table shows KV-440X MAWP as 40.0 bar at 30 °C and 20 °C, 38.2 bar at 80 °C, 34.0 bar at 120 °C, 28.4 bar at 150 °C, and "Not permitted" at 180 °C. [1] The parameter table (page 3) states: "Maximum allowable working pressure 25 bar 40 bar" (KV-440 / KV-440X). [3] The declaration of conformity extract (pages 7-8, Appendix B) states: "MAWP at 20 °C 25 bar 40 bar" (KV-440 / KV-440X). [2] Q3 2026 Business Review (slide 8) reports inventory and working capital figures and does not state the KV-440X MAWP. [5] Procurement and Compliance Policy (page 4, section 7) covers exceptions and does not state the KV-440X MAWP. [7]

- **[c2] Full temperature range (KV-440X):** The full temperature range of the KV-440X is −30 °C to 150 °C. [1] Product Technical Specifications (page 3, section 5.2) states: "The KV-440X is rated for 30 °C to 150 °C." [1] The parameter table (page 3) states: "Temperature range 20 to 120 °C 30 to 150 °C" (KV-440 / KV-440X). [3] The declaration of conformity extract (pages 7-8, Appendix B) states: "Temperature range 20 to 120 °C 30 to 150 °C" (KV-440 / KV-440X). [2] FY2025 Annual Report (pages 4-5) does not state the KV-440X temperature range. [4] Product Technical Specifications (page 4, section 8) describes testing and PED classification and does not state the KV-440X temperature range. [6] FY2026 Annual Report (pages 19-20) lists product family revenue and does not state the KV-440X temperature range. [8]

- **Other sources (no MAWP or temperature range stated):** FY2025 Annual Report (page 9) discusses product liability and does not state the requested values. [9] FY2026 Annual Report (pages 4-6) discusses operations and financial review and does not state the requested values. [10] Supplier Agreement Original 2023 (page 6, Schedules 1-2) lists products/charges and does not state the requested values. [11] Supplier Agreement Original 2023 (pages 1-2) identifies parties and term and does not state the requested values. [12] Supplier Agreement Revised 2026 (page 5, Schedule B) adds KV-440X products but does not state MAWP or temperature range. [13] Supplier Agreement Revised 2026 (page 3, section 11) covers notices and does not state the requested values. [14] Procurement and Compliance Policy (page 7, Appendix A) lists KV-440X castings as critical components but does not state MAWP or temperature range. [15] Internal Audit Report (page 7) lists action items and does not state the requested values. [16]

**Consistency/conflict:** All sources that specify these values are consistent (MAWP 40 bar at 20 °C; temperature range −30 °C to 150 °C). [1] [2] [3]
```

**Citations:**
- `[1]` `Product_Technical_Specifications.pdf` p.3–3 (section: `None`, verified: `verified`): "5.1 The maximum allowable working pressure (MAWP) is 25 bar for the KV-440 and 40 bar for the KV-440X at 20 \u00b0C, derated as set out below.\nMaximum allowable working pressure by temperature (bar)\nTemperature KV-440 KV-440X"
- `[2]` `Product_Technical_Specifications.pdf` p.7–8 (section: `None`, verified: `verified`): "Appendix B \u2014 Declaration of conformity (extract)\nThe declaration supplied with each valve states: the manufacturer (Kestrelvale Manufacturing Ltd, Sheffield); the product description and model; the directive applied (201"
- `[3]` `Product_Technical_Specifications.pdf` p.3–3 (section: `None`, verified: `verified`): "Parameter KV-440 KV-440X\nMaximum allowable working pressure 25 bar 40 bar\nTemperature range 20 to 120 \u00b0C 30 to 150 \u00b0C\nLeakage class (ISO 5208) Rate A (zero leakage) Rate A (zero leakage)\nDesign cycles 50,000 100,000\nCv a"
- `[4]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[5]` `Q3_2026_Business_Review.pptx` p.8–8 (section: `Slide 8`, verified: `verified`): "## Slide 8\nInventory and working capital\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Inventory \u00a319.4m at 30 September, 69 days of cost of sales\n\u2022 FFKM buffer of \u00a31.8m held ahead of the supplier shutdown\n\u2022 R"
- `[6]` `Product_Technical_Specifications.pdf` p.4–4 (section: `None`, verified: `verified`): "8.1 Every valve is hydrostatically tested at 1.5 times the MAWP for a minimum of 60 seconds.\nShell and seat tests are recorded on the test certificate supplied with each valve.\n8.2 Type testing comprises: shell test, sea"
- `[7]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "7. Exceptions 7.1 A departure from this policy is permitted only under a documented exception. Exceptions are not retrospective: an exception must be approved before the commitment is made. 7.2 Exception requests must be"
- `[8]` `FY2026_Annual_Report.pdf` p.19–20 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The company has 40,000,000 ordinary shares of \u00a30.10 each in issue at 31 December 2026 (2025: 40,000,000).\nNo shares were issued, bought back or cancelled during the year.\nAppendix: revenue and gross profit by product fam"
- `[9]` `FY2025_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Components are used in pressurised systems.\nA systematic quality failure could give rise to recall, contractual liability or personal injury claims.\nThe group carries product liability insurance of \u00a310m per occurrence an"
- `[10]` `FY2026_Annual_Report.pdf` p.4–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.\nDaniel Okafor\nChief E"
- `[11]` `Supplier_Agreement_Original_2023.pdf` p.6–6 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267\nSchedule 1 \u2014 Products\n| Product code | Description | Material | Nominal bore |\n| --- | --- | --- | --- |\n| TAR-SEAL-220-25 | PS-"
- `[12]` `Supplier_Agreement_Original_2023.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nFramework Supply Agreement Dated 1 March 2023\n| Reference | Framework Supply Agreement \u2014 Tarnwell Polymers Ltd |\n| --- | --- |\n| Supplier | Tarnwell Polymers Ltd |\n| Supplier number | SUP-00"
- `[13]` `Supplier_Agreement_Revised_2026.docx` p.5–5 (section: `Schedule B — Products added to Schedule 1`, verified: `verified`): "## Schedule B \u2014 Products added to Schedule 1\nWith effect from the Price Reduction Date, the following Products are added to Schedule 1 to the Original Agreement.\nThe Charges for these Products are derived by applying the"
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.3–3 (section: `11. Notices`, verified: `verified`): "## 11. Notices\n11.1 Clause 18.1 is amended so that notices relating to a breach, a termination or a dispute must be sent by recorded post and by email, and are effective only when both have been sent.\n11.2 The Supplier's"
- `[15]` `Procurement_and_Compliance_Policy.pdf` p.7–7 (section: `None`, verified: `verified`): "Procurement and Compliance Policy Kestrelvale Manufacturing Ltd \u00b7 08841267\nAppendix A \u2014 Critical components\nThe following categories are designated critical components for the purposes of clause 6.4.\nThe list is maintain"
- `[16]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "| Ref | Owner | Due date | Accepted |\n| --- | --- | --- | --- |\n| F-01 | Head of Procurement | 30 April 2027 | Yes |\n| F-02 | Group Financial Controller | 31 December 2026 | Yes |\n| F-03 | Group Financial Controller | 31"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - **[c1] Maximum allowable working pressure (KV-440X):** The maximum allowable working pressure (MAWP) for the KV-440X is 40 bar at 20 °C (derated by temperature). [1] — _reason: Evidence states KV-440X MAWP 40 bar at 20 °C, derated._
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): Product Technical Specifications (page 3, section 5.1) states: "The maximum allowable working pressure (MAWP) is 25 bar for the KV-440 and 40 bar for the KV-440X at 20 °C, derated as set out below." [1] The same page's derating table shows KV-440X MAWP as 40.0 bar at 30 °C and 20 °C, 38.2 bar at 80 °C, 34.0 bar at 120 °C, 28.4 bar at 150 °C, and "Not permitted" at 180 °C. [1] — _reason: _
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): The parameter table (page 3) states: "Maximum allowable working pressure 25 bar 40 bar" (KV-440 / KV-440X). [3] — _reason: Parameter table shows 25 bar KV-440 and 40 bar KV-440X._
- `supported` (verifier=`entailment`, markers=`[2]`, comps=`['c2']`): The declaration of conformity extract (pages 7-8, Appendix B) states: "MAWP at 20 °C 25 bar 40 bar" (KV-440 / KV-440X). [2] — _reason: Declaration extract shows MAWP at 20 °C 25 bar and 40 bar._
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): Q3 2026 Business Review (slide 8) reports inventory and working capital figures and does not state the KV-440X MAWP. [5] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[7]`, comps=`['c1']`): Procurement and Compliance Policy (page 4, section 7) covers exceptions and does not state the KV-440X MAWP. [7] — _reason: _
- `partial` (verifier=`entailment`, markers=`[1]`, comps=`['c2']`): - **[c2] Full temperature range (KV-440X):** The full temperature range of the KV-440X is −30 °C to 150 °C. [1] — _reason: Upper bound 150 °C matches; lower bound is 30 °C, not −30 °C._
- `unsupported` (verifier=`lexical`, markers=`[1, 3]`, comps=`['c2']`): Product Technical Specifications (page 3, section 5.2) states: "The KV-440X is rated for 30 °C to 150 °C." [1] The parameter table (page 3) states: "Temperature range 20 to 120 °C 30 to 150 °C" (KV-440 / KV-440X). [3] — _reason: _
- `supported` (verifier=`entailment`, markers=`[2]`, comps=`['c2']`): The declaration of conformity extract (pages 7-8, Appendix B) states: "Temperature range 20 to 120 °C 30 to 150 °C" (KV-440 / KV-440X). [2] — _reason: Declaration extract states temperature range 30 to 150 °C for KV-440X._
- `supported` (verifier=`entailment`, markers=`[4]`, comps=`['c2']`): FY2025 Annual Report (pages 4-5) does not state the KV-440X temperature range. [4] — _reason: FY2025 report excerpt contains no KV-440X temperature range._
- `unsupported` (verifier=`lexical`, markers=`[6]`, comps=`['c2']`): Product Technical Specifications (page 4, section 8) describes testing and PED classification and does not state the KV-440X temperature range. [6] — _reason: _
- `supported` (verifier=`entailment`, markers=`[8]`, comps=`['c2']`): FY2026 Annual Report (pages 19-20) lists product family revenue and does not state the KV-440X temperature range. [8] — _reason: FY2026 product family table contains no KV-440X temperature range._
- `unsupported` (verifier=`lexical`, markers=`[9]`, comps=`['c2']`): - **Other sources (no MAWP or temperature range stated):** FY2025 Annual Report (page 9) discusses product liability and does not state the requested values. [9] — _reason: _
- `supported` (verifier=`entailment`, markers=`[10]`, comps=`['c1']`): FY2026 Annual Report (pages 4-6) discusses operations and financial review and does not state the requested values. [10] — _reason: Operations/financial review excerpt does not state the requested values._
- `unsupported` (verifier=`lexical`, markers=`[11]`, comps=`['c2']`): Supplier Agreement Original 2023 (page 6, Schedules 1-2) lists products/charges and does not state the requested values. [11] — _reason: _
- `supported` (verifier=`entailment`, markers=`[12]`, comps=`['c1']`): Supplier Agreement Original 2023 (pages 1-2) identifies parties and term and does not state the requested values. [12] — _reason: Agreement shows parties and term, no requested MAWP or temperature values._
- `unsupported` (verifier=`lexical`, markers=`[13]`, comps=`['c2']`): Supplier Agreement Revised 2026 (page 5, Schedule B) adds KV-440X products but does not state MAWP or temperature range. [13] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[14]`, comps=`['c1']`): Supplier Agreement Revised 2026 (page 3, section 11) covers notices and does not state the requested values. [14] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[15]`, comps=`['c2']`): Procurement and Compliance Policy (page 7, Appendix A) lists KV-440X castings as critical components but does not state MAWP or temperature range. [15] — _reason: _
- `supported` (verifier=`entailment`, markers=`[16]`, comps=`['c1']`): Internal Audit Report (page 7) lists action items and does not state the requested values. [16] — _reason: Internal audit action items list contains no requested values._
- `unsupported` (verifier=`entailment`, markers=`[1, 2, 3]`, comps=`['c2']`): **Consistency/conflict:** All sources that specify these values are consistent (MAWP 40 bar at 20 °C; temperature range −30 °C to 150 °C). [1] [2] [3] — _reason: Sources show 30 °C to 150 °C, not −30 °C; MAWP consistent._

### Q03 (direct_factual · easy)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `103449.24` (server `103422`) | ret `4863.97` | gen `52545.42` | ver `20006.0`
- **Tokens & Cost:** gen `6610/703` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `4445/0` (`$0.0` `known_free_tier`) | ledger delta `13022`

**Submitted Prompt:**
```text
Under the 2026 variation deed, which law governs the agreement and which courts have jurisdiction?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: England and Wales

- **[c1] Governing law (2026 variation deed):** The 2026 variation deed is governed by the laws of England and Wales. [4] Supplier Agreement Revised 2026 (page 4, clause 13.3) states: "This Deed is governed by the laws of England and Wales, and the parties submit to the exclusive jurisdiction of the courts of England and Wales." [4] The deed is identified as the variation deed dated 18 June 2026 relating to the Framework Supply Agreement dated 1 March 2023. [1] The Revised Agreement is the Original Agreement as varied by this Deed, with effect from 1 July 2026. [5]

- **[c2] Jurisdiction (2026 variation deed):** The courts of England and Wales have exclusive jurisdiction under the 2026 variation deed. [4] Supplier Agreement Revised 2026 (page 4, clause 13.3) states: "the parties submit to the exclusive jurisdiction of the courts of England and Wales." [4]

- **Consistency / no conflict on these points:** The original 2023 agreement contains the same governing law and jurisdiction. [13] [14] Supplier Agreement Original 2023 (page 5, clause 19.1–19.2) states: "This Agreement and any dispute arising out of or in connection with it are governed by the laws of England and Wales." and "The parties submit to the exclusive jurisdiction of the courts of England and Wales." [14] No conflicting governing-law or jurisdiction statement for the 2026 variation deed is stated in the provided sources. [1] [4] [13] [14]

- **Other sources (no governing law or jurisdiction stated for the 2026 variation deed):** Board Meeting Minutes (12 February 2026) record exception EX-2026-03 but do not state governing law or jurisdiction. [2] Internal Audit Report 2026 (pages 3–4) reports rebate accrual and purchase-order findings but does not state governing law or jurisdiction. [3] Board Meeting Minutes (14 May 2026) ratify EX-2026-03 but do not state governing law or jurisdiction. [6] Supplier Agreement Revised 2026 (page 2, clause 4) covers the rebate but does not state governing law or jurisdiction. [7] Q3 2026 Business Review (slide 5) summarizes the variation deed but does not state governing law or jurisdiction. [8] FY2025 Annual Report (pages 12–14) covers directors' responsibilities and auditor opinion but does not state governing law or jurisdiction. [9] FY2025 Annual Report (pages 11–12) covers the directors' report but does not state governing law or jurisdiction. [10] FY2026 Annual Report (pages 14–17) contains financial statements but does not state governing law or jurisdiction. [11] FY2026 Annual Report (pages 13–15) contains the auditor's report and income statement but does not state governing law or jurisdiction. [12] Procurement and Compliance Policy (pages 2–3) covers tendering and single-source rules but does not state governing law or jurisdiction. [15] Product Technical Specifications (pages 3–4) cover valve performance but do not state governing law or jurisdiction. [16]
```

**Citations:**
- `[1]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[2]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "4. Procurement exception EX-2026-03. The Head of Procurement presented a request under clause 7 of PRO-PR-004 for an exception covering (a) the continuation of single-source supply from Tarnwell Polymers Ltd pending exec"
- `[3]` `Internal_Audit_Report_2026.pdf` p.3–4 (section: `None`, verified: `verified`): "Owner: Tomasz Wieczorek.\nDue: 30 April 2027.\nF-02 \u2014 FY2026 rebate not accrued (Medium) Condition.\nUnder the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced va"
- `[4]` `Supplier_Agreement_Revised_2026.docx` p.4–4 (section: `13. General`, verified: `verified`): "## 13. General\n13.1 This Deed is the entire agreement between the parties in respect of its subject matter and supersedes all prior negotiations, representations and understandings relating to it.\n13.2 No variation of th"
- `[5]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `1. Definitions and interpretation`, verified: `verified`): "## 1. Definitions and interpretation\n1.1 In this Deed, unless the context otherwise requires, words and expressions defined in the Original Agreement have the same meanings when used in this Deed.\n1.2 \u201cEffective Date\u201d me"
- `[6]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 14 May 2026`, verified: `verified`): "1. Audit Committee report. P. Raghunathan reported that the Audit Committee had met on 7 May 2026 and had RATIFIED exception EX-2026-03 approved by the board on 12 February 2026, noting that the arrangement was temporary"
- `[7]` `Supplier_Agreement_Revised_2026.docx` p.2–2 (section: `4. Rebate`, verified: `verified`): "## 4. Rebate\n4.1 Clause 8.2 of the Original Agreement and Schedule 4 are deleted and replaced with the provisions set out in Schedule A to this Deed.\n4.2 The revised rebate applies to the Contract Year commencing 1 March"
- `[8]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[9]` `FY2025_Annual_Report.pdf` p.12–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 12 of 20\nStatement of directors' responsibilities\nThe directors are responsible for preparing the Annual Report and the financial statements i"
- `[10]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"
- `[11]` `FY2026_Annual_Report.pdf` p.14–17 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `partial`): "Page 14 of 20\nConsolidated income statement\nFor the year ended 31 December 2026\n2026 2025\nRevenue 156,240 148,610\nCost of sales (102,880) (96,470)\nGross profit 53,360 52,140\nDistribution costs (18,240) (17,380)\nAdministr"
- `[12]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[13]` `Supplier_Agreement_Original_2023.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nFramework Supply Agreement Dated 1 March 2023\n| Reference | Framework Supply Agreement \u2014 Tarnwell Polymers Ltd |\n| --- | --- |\n| Supplier | Tarnwell Polymers Ltd |\n| Supplier number | SUP-00"
- `[14]` `Supplier_Agreement_Original_2023.pdf` p.5–5 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "19. Governing law and disputes 19.1  This Agreement and any dispute arising out of or in connection with it are governed by the laws of England and Wales. 19.2  The parties submit to the exclusive jurisdiction of the cou"
- `[15]` `Procurement_and_Compliance_Policy.pdf` p.2–3 (section: `None`, verified: `partial`): "Page 2 of 8\n4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.\n4."
- `[16]` `Product_Technical_Specifications.pdf` p.3–4 (section: `None`, verified: `verified`): "7.1 The table below states the flow coefficient (Cv) at the nominal bore.\nValues are measured at 20 \u00b0C with water and are stated for the fully open position.\nFlow coefficient by nominal bore\nNominal bore KV-440 Cv KV-440"

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c1']`): - **[c1] Governing law (2026 variation deed):** The 2026 variation deed is governed by the laws of England and Wales. [4] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[4, 1]`, comps=`['c2', 'c1']`): Supplier Agreement Revised 2026 (page 4, clause 13.3) states: "This Deed is governed by the laws of England and Wales, and the parties submit to the exclusive jurisdiction of the courts of England and Wales." [4] The deed is identified as the variation deed dated 18 June 2026 relating to the Framework Supply Agreement dated 1 March 2023. [1] — _reason: _
- `error` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): The Revised Agreement is the Original Agreement as varied by this Deed, with effect from 1 July 2026. [5] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c2']`): - **[c2] Jurisdiction (2026 variation deed):** The courts of England and Wales have exclusive jurisdiction under the 2026 variation deed. [4] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c2', 'c1']`): Supplier Agreement Revised 2026 (page 4, clause 13.3) states: "the parties submit to the exclusive jurisdiction of the courts of England and Wales." [4] — _reason: _
- `error` (verifier=`entailment`, markers=`[13, 14]`, comps=`['c1']`): - **Consistency / no conflict on these points:** The original 2023 agreement contains the same governing law and jurisdiction. [13] [14] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[14, 1, 4, 13]`, comps=`['c1', 'c2']`): Supplier Agreement Original 2023 (page 5, clause 19.1–19.2) states: "This Agreement and any dispute arising out of or in connection with it are governed by the laws of England and Wales." and "The parties submit to the exclusive jurisdiction of the courts of England and Wales." [14] No conflicting governing-law or jurisdiction statement for the 2026 variation deed is stated in the provided sources. [1] [4] [13] [14] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c1', 'c2']`): - **Other sources (no governing law or jurisdiction stated for the 2026 variation deed):** Board Meeting Minutes (12 February 2026) record exception EX-2026-03 but do not state governing law or jurisdiction. [2] — _reason: _
- `error` (verifier=`entailment`, markers=`[3]`, comps=`['c1', 'c2']`): Internal Audit Report 2026 (pages 3–4) reports rebate accrual and purchase-order findings but does not state governing law or jurisdiction. [3] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[6]`, comps=`['c2', 'c1']`): Board Meeting Minutes (14 May 2026) ratify EX-2026-03 but do not state governing law or jurisdiction. [6] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[7]`, comps=`['c1']`): Supplier Agreement Revised 2026 (page 2, clause 4) covers the rebate but does not state governing law or jurisdiction. [7] — _reason: _
- `error` (verifier=`entailment`, markers=`[8]`, comps=`['c2', 'c1']`): Q3 2026 Business Review (slide 5) summarizes the variation deed but does not state governing law or jurisdiction. [8] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[9]`, comps=`['c1']`): FY2025 Annual Report (pages 12–14) covers directors' responsibilities and auditor opinion but does not state governing law or jurisdiction. [9] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[10]`, comps=`['c2', 'c1']`): FY2025 Annual Report (pages 11–12) covers the directors' report but does not state governing law or jurisdiction. [10] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): FY2026 Annual Report (pages 14–17) contains financial statements but does not state governing law or jurisdiction. [11] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[12]`, comps=`['c2', 'c1']`): FY2026 Annual Report (pages 13–15) contains the auditor's report and income statement but does not state governing law or jurisdiction. [12] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[15]`, comps=`['c1', 'c2']`): Procurement and Compliance Policy (pages 2–3) covers tendering and single-source rules but does not state governing law or jurisdiction. [15] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[16]`, comps=`['c1']`): Product Technical Specifications (pages 3–4) cover valve performance but do not state governing law or jurisdiction. [16] — _reason: verification timed out after 20s_

### Q04 (direct_factual · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `92882.7` (server `92859`) | ret `2562.93` | gen `43735.56` | ver `20015.0`
- **Tokens & Cost:** gen `10434/399` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `4873/0` (`$0.0` `known_free_tier`) | ledger delta `17814`

**Submitted Prompt:**
```text
Who chairs the Audit Committee, and who is the company's Head of Procurement?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Raghunathan; Wieczorek

- **Audit Committee chair:** Priya Raghunathan chairs the Audit Committee [3][7]. The FY2026 Annual Report board table lists: "Priya Raghunathan Non-executive, Audit Committee Chair 2022" [3]. The FY2025 Annual Report board table lists the same role: "Priya Raghunathan Non-executive, Audit Committee Chair 2022" [7]. The FY2025 Annual Report also states: "It comprises two independent non-executive directors and is chaired by Priya Raghunathan, who is a qualified accountant." [7]. The 14 May 2026 board minutes record: "P. Raghunathan reported that the Audit Committee had met on 7 May 2026..." [19].

- **Head of Procurement:** Tomasz Wieczorek is the Head of Procurement [4][5][27]. The 12 February 2026 board minutes record attendance as: "T. Wieczorek (Head of Procurement, items 4 to 6)." [5]. The Internal Audit Report identifies the owner of finding F-01 as: "Owner: Tomasz Wieczorek." and states: "The Head of Procurement will commission an independent should-cost review in the first quarter of 2027..." [4]. The Internal Audit Report also identifies the owner of finding F-07 as: "Owner: Tomasz Wieczorek." [27].

- **Other provided sources:** The remaining provided sources reference the Audit Committee and/or Head of Procurement role but do not name the Audit Committee chair or the Head of Procurement [1][2][6][8][9][10][11][12][13][14][15][16][17][18][20][21][22][23][24][25][26][28][29][30].
```

**Citations:**
- `[1]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "The review was led by Fiona Adeyemi, Head of Internal Audit, supported by one internal auditor and one co-source specialist from Marchmont Advisory.\nThe co-source specialist did not perform work on any supplier with whic"
- `[2]` `Procurement_and_Compliance_Policy.pdf` p.7–7 (section: `None`, verified: `verified`): "Procurement and Compliance Policy Kestrelvale Manufacturing Ltd \u00b7 08841267\nAppendix A \u2014 Critical components\nThe following categories are designated critical components for the purposes of clause 6.4.\nThe list is maintain"
- `[3]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[4]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[5]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "## Meeting held 12 February 2026\nPresent: M.\nEllery (Chair), D.\nOkafor, R.\nThorne, P.\nRaghunathan, G.\nLansdowne.\nIn attendance: H.\nMarsh (Company Secretary), T.\nWieczorek (Head of Procurement, items 4 to 6)."
- `[6]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "| Date | Milestone | Owner |\n| --- | --- | --- |\n| 20 Nov 2026 | Duplicate payment report reconfigured (F-06 closed) | Group Financial Controller |\n| 30 Nov 2026 | Monthly rebate accrual live (F-02) | Group Financial Con"
- `[7]` `FY2025_Annual_Report.pdf` p.9–11 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The external procurement review identified gaps in contract record-keeping and in the consistency of approval evidence for single-source awards.\nA remediation programme is underway and is expected to complete by the thir"
- `[8]` `Supplier_Agreement_Original_2023.pdf` p.2–2 (section: `None`, verified: `verified`): "4. Supply obligations and forecasts 4.1  The Supplier shall supply the Products in accordance with purchase orders accepted by it and with the Specification. 4.2  The Customer shall provide a rolling twelve-month forecas"
- `[9]` `Supplier_Agreement_Revised_2026.docx` p.3–3 (section: `8. Compliance audit rights`, verified: `verified`): "## 8. Compliance audit rights\n8.1 A new clause 14.5 shall be inserted as follows:\n\u201c14.5 The Supplier shall permit the Customer, on not less than 30 days' written notice and not more than once in any twelve-month period, "
- `[10]` `Product_Technical_Specifications.pdf` p.4–4 (section: `None`, verified: `verified`): "8.1 Every valve is hydrostatically tested at 1.5 times the MAWP for a minimum of 60 seconds.\nShell and seat tests are recorded on the test certificate supplied with each valve.\n8.2 Type testing comprises: shell test, sea"
- `[11]` `Q3_2026_Business_Review.pptx` p.2–2 (section: `Slide 2`, verified: `verified`): "## Slide 2\nAgenda\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Trading performance \u2014 nine months to September\n\u2022 Segment review\n\u2022 Procurement and the Tarnwell variation\n\u2022 Operational metrics: delivery, qualit"
- `[12]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Index`, verified: `verified`): "## Sheet: Index\n| Kestrelvale Manufacturing Ltd |  |\n| --- | --- |\n| Consolidated financial statements \u2014 working file |  |\n| Year ended 31 December 2026 |  |\n| Prepared by | Jonathan Peel, Group Financial Controller |\n| "
- `[13]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[14]` `FY2026_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.\nThis is the fourth consecutive year of dividend growth.\nThe board has also approved a \u00a34.2m investment in a th"
- `[15]` `Supplier_Agreement_Original_2023.pdf` p.6–7 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "The quality target is not more than 250 defective parts per million.\n3  The Supplier shall submit a corrective action plan within ten Business Days of a written request following any month in which either target is misse"
- `[16]` `Supplier_Agreement_Revised_2026.docx` p.3–4 (section: `12. Relationship management and transition`, verified: `verified`): "## 12. Relationship management and transition\n12.1 Each party shall appoint a relationship manager with authority to resolve operational issues.\nThe Customer's relationship manager is the Head of Procurement, and the Sup"
- `[17]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "7. Exceptions 7.1 A departure from this policy is permitted only under a documented exception. Exceptions are not retrospective: an exception must be approved before the commitment is made. 7.2 Exception requests must be"
- `[18]` `Product_Technical_Specifications.pdf` p.5–6 (section: `None`, verified: `verified`): "15.1 Manual operation is by a 120 mm handwheel with an anti-clockwise opening direction.\nThe stem accepts a 14 mm square drive for a portable actuator.\n15.2 The AC-40 pneumatic actuator is available for both models and i"
- `[19]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 14 May 2026`, verified: `verified`): "1. Audit Committee report. P. Raghunathan reported that the Audit Committee had met on 7 May 2026 and had RATIFIED exception EX-2026-03 approved by the board on 12 February 2026, noting that the arrangement was temporary"
- `[20]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[21]` `Financial_Statements_FY2026.xlsx` p.2–2 (section: `Sheet: Cash Flow`, verified: `verified`): "## Sheet: Cash Flow\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated cash flow statement (summary) |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  | "
- `[22]` `Procurement_and_Compliance_Policy.pdf` p.5–5 (section: `None`, verified: `verified`): "| Role | Responsibility |\n| --- | --- |\n| Board | Approves this policy and contracts above \u00a31,500,000 |\n| Audit Committee | Ratifies single-source awards above \u00a3150,000 and exceptions above \u00a3500,000 |\n| Chief Financial O"
- `[23]` `Internal_Audit_Report_2026.pdf` p.6–7 (section: `None`, verified: `verified`): "5.1 The ERP migration completed in March 2026 created 14 duplicate vendor sub-accounts, three of which were used for trading in the period.\nAccess to the vendor master file is restricted to four users in finance; we foun"
- `[24]` `Product_Technical_Specifications.pdf` p.4–4 (section: `None`, verified: `verified`): "10.1 Valves may be installed in any orientation, but the preferred orientation is with the stem vertical or horizontal.\nThe body must not be used as a pipe support.\n10.2 Flanged connections must be tightened in a cross p"
- `[25]` `Supplier_Agreement_Revised_2026.docx` p.5–5 (section: `Annex 2 — Illustration of the price adjustment`, verified: `verified`): "## Annex 2 \u2014 Illustration of the price adjustment\nThe following table illustrates the effect of clause 3.1 on the principal Products.\nFigures are per unit in pounds sterling and are provided for illustration only; the Ch"
- `[26]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The 2024 seal failure claim was settled in July 2026 for \u00a30.35m, which was within the provision carried at 31 December 2025.\nNo other material claims are outstanding."
- `[27]` `Internal_Audit_Report_2026.pdf` p.5–6 (section: `None`, verified: `verified`): "Seven of 42 records in the contract register had no review date, and five of those had no signed contract attached.\nCriteria.\nClauses 9.1 to 9.3 of PRO-PR-004.\nEffect.\nThe group cannot demonstrate that those contracts re"
- `[28]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "8.1 A draft of this report was issued to the Chief Financial Officer and the Head of Procurement on 6 November 2026.\nManagement responses were received on 20 November 2026 and are incorporated without material change.\n8."
- `[29]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "7. Quality, warranties and remedies 7.1  The Supplier warrants that each Product shall conform to the Specification, be free from defects in design, material and workmanship, and comply with all applicable law, including"
- `[30]` `Procurement_and_Compliance_Policy.pdf` p.3–3 (section: `None`, verified: `verified`): "5.2 The business case for a single-source award must set out the technical or commercial reason, the alternatives considered, the proposed price benchmark and the duration of the proposed award.\n5.3 Single-source awards "

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[3, 7]`, comps=`['c1']`): - **Audit Committee chair:** Priya Raghunathan chairs the Audit Committee [3][7]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): The FY2026 Annual Report board table lists: "Priya Raghunathan Non-executive, Audit Committee Chair 2022" [3]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): The FY2025 Annual Report board table lists the same role: "Priya Raghunathan Non-executive, Audit Committee Chair 2022" [7]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): The FY2025 Annual Report also states: "It comprises two independent non-executive directors and is chaired by Priya Raghunathan, who is a qualified accountant." [7]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): The 14 May 2026 board minutes record: "P. — _reason: _
- `error` (verifier=`entailment`, markers=`[19]`, comps=`['c1']`): Raghunathan reported that the Audit Committee had met on 7 May 2026..." [19]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[4, 5, 27]`, comps=`['c1']`): - **Head of Procurement:** Tomasz Wieczorek is the Head of Procurement [4][5][27]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): The 12 February 2026 board minutes record attendance as: "T. — _reason: _
- `error` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): Wieczorek (Head of Procurement, items 4 to 6)." [5]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): The Internal Audit Report identifies the owner of finding F-01 as: "Owner: Tomasz Wieczorek." and states: "The Head of Procurement will commission an independent should-cost review in the first quarter of 2027..." [4]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[27]`, comps=`['c1']`): The Internal Audit Report also identifies the owner of finding F-07 as: "Owner: Tomasz Wieczorek." [27]. — _reason: _
- `error` (verifier=`entailment`, markers=`[1, 2, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 23, 24, 25, 26, 28, 29, 30]`, comps=`['c1']`): - **Other provided sources:** The remaining provided sources reference the Audit Committee and/or Head of Procurement role but do not name the Audit Committee chair or the Head of Procurement [1][2][6][8][9][10][11][12][13][14][15][16][17][18][20][21][22][23][24][25][26][28][29][30]. — _reason: verification timed out after 20s_

### Q05 (direct_factual · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `79885.22` (server `79864`) | ret `2933.3` | gen `51809.33` | ver `10990.0`
- **Tokens & Cost:** gen `11192/579` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2003/89` (`$0.0` `known_free_tier`) | ledger delta `16468`

**Submitted Prompt:**
```text
How many ordinary shares does the company have in issue, and what interim dividend per share did it pay in 2026?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 40,000,000 shares; 3.10p

- **Ordinary shares in issue:** FY2026 Annual Report (page 19-20, Appendix) states: "The company has 40,000,000 ordinary shares of £0.10 each in issue at 31 December 2026 (2025: 40,000,000)." [2] It also states: "No shares were issued, bought back or cancelled during the year." [2] FY2025 Annual Report (page 16, Consolidated balance sheet) is consistent, showing: "Share capital 4,000 4,000" (2025/2024, £000). [6] Calculation: 40,000,000 × £0.10 = £4,000,000 (£4,000k), consistent with the stated share capital. [2][6]

- **Interim dividend per share paid in 2026:** FY2026 Annual Report (page 11, Directors' report) states: "An interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (£1,240,000)." [13] Board Meeting Minutes (10 September 2026, page 3) states: "3. Dividend. The board approved the payment of an interim dividend of 3.10p per ordinary share, amounting to £1,240,000, payable on 30 September 2026." [4] Calculation: 3.10p × 40,000,000 = £1,240,000, consistent with the stated amount. [2][4][13]

- **Different-period figures (not a conflict on the 2026 interim):** FY2025 Annual Report (page 11-12, Directors' report) states: "An interim dividend of 2.70p per ordinary share was paid on 30 September 2025 (£1,080,000)." [1] FY2025 Annual Report (page 19) states: "Dividends paid during the year totalled £2,200,000, comprising the 2024 final dividend of 2.80p per share (£1,120,000) and the 2025 interim dividend of 2.70p per share (£1,080,000)." [22] FY2026 Annual Report (page 2-3, Chair's statement) states: "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p." [24] These refer to 2025 or recommended/final dividends, not the 2026 interim dividend paid. [1][4][13][22][24]
```

**Citations:**
- `[1]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"
- `[2]` `FY2026_Annual_Report.pdf` p.19–20 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The company has 40,000,000 ordinary shares of \u00a30.10 each in issue at 31 December 2026 (2025: 40,000,000).\nNo shares were issued, bought back or cancelled during the year.\nAppendix: revenue and gross profit by product fam"
- `[4]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 10 September 2026`, verified: `verified`): "3. Dividend. The board approved the payment of an interim dividend of 3.10p per ordinary share, amounting to \u00a31,240,000, payable on 30 September 2026."
- `[6]` `FY2025_Annual_Report.pdf` p.15–17 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `partial`): "Page 15 of 20\nConsolidated income statement\nFor the year ended 31 December 2025\n2025 2024\nRevenue 148,610 139,820\nCost of sales (96,470) (92,310)\nGross profit 52,140 47,510\nDistribution costs (17,380) (16,110)\nAdministra"
- `[13]` `FY2026_Annual_Report.pdf` p.11–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nDividends\nAn interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (\u00a31,240,000).\nThe directors"
- `[22]` `FY2025_Annual_Report.pdf` p.19–19 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Dividends paid during the year totalled \u00a32,200,000, comprising the 2024 final dividend of 2.80p per share (\u00a31,120,000) and the 2025 interim dividend of 2.70p per share (\u00a31,080,000)."
- `[24]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[2, 6]`, comps=`['c1']`): - **Ordinary shares in issue:** FY2026 Annual Report (page 19-20, Appendix) states: "The company has 40,000,000 ordinary shares of £0.10 each in issue at 31 December 2026 (2025: 40,000,000)." [2] It also states: "No shares were issued, bought back or cancelled during the year." [2] FY2025 Annual Report (page 16, Consolidated balance sheet) is consistent, showing: "Share capital 4,000 4,000" (2025/2024, £000). [6] — _reason: All share counts and consistency statements match cited evidence._
- `unsupported` (verifier=`lexical`, markers=`[2, 6]`, comps=`['c1']`): Calculation: 40,000,000 × £0.10 = £4,000,000 (£4,000k), consistent with the stated share capital. [2][6] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[13]`, comps=`['c1']`): - **Interim dividend per share paid in 2026:** FY2026 Annual Report (page 11, Directors' report) states: "An interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (£1,240,000)." [13] Board Meeting Minutes (10 September 2026, page 3) states: "3. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): Dividend. — _reason: _
- `supported` (verifier=`entailment`, markers=`[4, 2, 13]`, comps=`['c1']`): The board approved the payment of an interim dividend of 3.10p per ordinary share, amounting to £1,240,000, payable on 30 September 2026." [4] Calculation: 3.10p × 40,000,000 = £1,240,000, consistent with the stated amount. [2][4][13] — _reason: Dividend amount, date, and calculation match evidence._
- `supported` (verifier=`entailment`, markers=`[1, 22, 24, 4, 13]`, comps=`['c1']`): - **Different-period figures (not a conflict on the 2026 interim):** FY2025 Annual Report (page 11-12, Directors' report) states: "An interim dividend of 2.70p per ordinary share was paid on 30 September 2025 (£1,080,000)." [1] FY2025 Annual Report (page 19) states: "Dividends paid during the year totalled £2,200,000, comprising the 2024 final dividend of 2.80p per share (£1,120,000) and the 2025 interim dividend of 2.70p per share (£1,080,000)." [22] FY2026 Annual Report (page 2-3, Chair's statement) states: "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p." [24] These refer to 2025 or recommended/final dividends, not the 2026 interim dividend paid. [1][4][13][22][24] — _reason: Quoted figures and periods match; distinction is accurate._

### Q06 (numerical · easy)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `112283.19` (server `112261`) | ret `4474.29` | gen `66608.8` | ver `11076.0`
- **Tokens & Cost:** gen `8582/989` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `1824/150` (`$0.0` `known_free_tier`) | ledger delta `11545`

**Submitted Prompt:**
```text
By what percentage did revenue grow from FY2025 to FY2026? Give the figure to one decimal place.

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 5.1%

- **[c1] Revenue growth (FY2025 to FY2026):** Consolidated revenue was £156,240k in FY2026 and £148,610k in FY2025, so growth was (£156,240k − £148,610k) ÷ £148,610k × 100 = £7,630k ÷ £148,610k × 100 = 5.1% (Financial Statements FY2026, Income Statement) [5]. The same totals are supported by the segment analysis (Fluid Handling £74,890k/£71,240k, Precision Seals £41,260k/£39,880k, Distribution & Service £26,410k/£24,600k, Industrial Coatings £13,680k/£12,890k; totals £156,240k/£148,610k) (Financial Statements FY2026, Segment Analysis) [1]. FY2026 Annual Report (p. 18) reports destination revenue of £98.4m UK, £39.2m Europe, £18.6m rest of world (2025: £96.2m, £36.9m, £15.5m), totaling £156.2m (2025: £148.6m), which is consistent with 5.1% growth on a rounded basis ((£156.2m − £148.6m) ÷ £148.6m × 100 = 5.1%) [13]. FY2025 Annual Report (p. 19) reports FY2025 destination revenue as UK £96.2m (2024: £91.6m), Europe £36.9m (2024: £33.2m), rest of world £15.5m (2024: £15.0m) [3]. FY2025 Annual Report (p. 1-3) states “Revenue grew 6.3% to £148.6m (2024: £139.8m)…” and “operating profit rose to £14.4m (2024: £12.1m)”, which is FY2024-to-FY2025 growth, not FY2025-to-FY2026 [11]. FY2025 Annual Report (p. 3-4) also states “Revenue grew 6.3% to £148.6m (2024: £139.8m)…” (FY2024-to-FY2025) [7]. Q3 2026 Business Review (slide 5) discusses the Tarnwell variation and does not state FY2025-to-FY2026 revenue growth [9].

- **[c2] Figure to one decimal place:** The revenue growth figure is 5.1% (one decimal place), as calculated above [1][5]. The sources assigned to this component do not state this figure: Procurement and Compliance Policy (p. 7-8) covers delegation, tender criteria, and records retention, not revenue growth [2]; Internal Audit Report (p. 7-8) defines severity ratings, not revenue growth [4]; Supplier Agreement Revised 2026 (p. 4) contains general legal terms, not revenue growth [6]; Product Technical Specifications (p. 5) gives valve dimensions, not revenue growth [8]; Internal Audit Report (p. 8) reports contract-register testing, not revenue growth [10].

- **Potential conflict in sources (reported, not resolved):** FY2025 Annual Report (p. 19) reports rest-of-world revenue £15.5m (2024: £15.0m) and destination totals implying £148.6m (2024: £139.8m) [3], while FY2025 Annual Report (p. 1-3) reports revenue £148.6m (2024: £139.8m) and operating profit £12.1m (2024) [11]; the revenue totals are consistent across these passages, but the cited figures differ by context (destination/rest-of-world figures vs. operating-profit figure) [3][11].

- **Other sources (no FY2025-to-FY2026 revenue growth figure stated):** Product Technical Specifications (p. 7) covers revision history and spare parts [12]; FY2025 Annual Report (p. 4-5) covers market/operational review and does not state FY2025-to-FY2026 revenue growth [14]; Supplier Agreement Original 2023 (p. 3) covers charges and payment terms [15]; FY2026 Annual Report (p. 9) covers stainless-steel price risk [16].
```

**Citations:**
- `[1]` `Financial_Statements_FY2026.xlsx` p.2–3 (section: `Sheet: Segment Analysis`, verified: `partial`): "## Sheet: Segment Analysis\n| Kestrelvale Manufacturing Ltd |  |  |  |  |\n| --- | --- | --- | --- | --- |\n| Operating segments |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |\n| Segment | Revenue FY2026 | "
- `[2]` `Procurement_and_Compliance_Policy.pdf` p.7–8 (section: `None`, verified: `verified`): "Where this summary differs from the operative clause, the operative clause prevails.\nAppendix D \u2014 Delegation of authority\nThe following limits apply to the approval of expenditure and contracts.\nA person may not approve "
- `[3]` `FY2025_Annual_Report.pdf` p.19–19 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Revenue is attributed to the country of destination of the goods.\nUnited Kingdom revenue was \u00a396.2m (2024: \u00a391.6m), Europe \u00a336.9m (2024: \u00a333.2m) and rest of world \u00a315.5m (2024: \u00a315.0m)."
- `[4]` `Internal_Audit_Report_2026.pdf` p.7–8 (section: `None`, verified: `verified`): "| Severity | Definition |\n| --- | --- |\n| High | Control failure with actual or likely material financial, regulatory or safety impact; Audit Committee attention required |\n| Medium | Control failure with limited financi"
- `[5]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Income Statement`, verified: `verified`): "## Sheet: Income Statement\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated income statement |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| L"
- `[6]` `Supplier_Agreement_Revised_2026.docx` p.4–4 (section: `13. General`, verified: `verified`): "## 13. General\n13.1 This Deed is the entire agreement between the parties in respect of its subject matter and supersedes all prior negotiations, representations and understandings relating to it.\n13.2 No variation of th"
- `[7]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[8]` `Product_Technical_Specifications.pdf` p.5–5 (section: `None`, verified: `verified`): "Principal dimensions (mm)\nModel Face to face Body OD Height Port thread Weight\nKV-440-25 110 58 96 G 1\" 1.42 kg\nKV-440-32 130 66 108 G 1\u00bc\" 1.86 kg\nKV-440-40 150 74 118 G 1\u00bd\" 2.61 kg\nKV-440-50 190 92 132 DN50 flanged 4.12"
- `[9]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[10]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "Twelve of the 42 records in the contract register were tested.\nThe table records the condition found against each record.\n\u201cReview overdue\u201d means that no review was recorded within the 24-month cycle required by clause 9."
- `[11]` `FY2025_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 12 March 2026\nThis document contains forward-looking statements.\nActual outcomes may differ material"
- `[12]` `Product_Technical_Specifications.pdf` p.7–7 (section: `None`, verified: `verified`): "Revision Date Change ECN\nA 14 May 2019 Initial release, KV-440 only ECN-0441\nB 4 March 2024 Added 50 mm flanged model; revised seat material ECN-0912\nC 12 September 2026 Added KV-440X; revised derating table; new section"
- `[13]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Revenue is recognised when control passes to the customer.\nUnited Kingdom revenue was \u00a398.4m (2025: \u00a396.2m), Europe \u00a339.2m (2025: \u00a336.9m) and rest of world \u00a318.6m (2025: \u00a315.5m).\nNo single customer represented more than "
- `[14]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[15]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "5. Charges, invoicing and payment 5.1  The Charges for each Product are set out in Schedule 2 and are exclusive of value added tax, which shall be added where applicable. 5.2  The Supplier shall invoice the Customer mont"
- `[16]` `FY2026_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Stainless steel prices rose 9% during 2026.\nSurcharge recovery lagged by one quarter in Industrial Coatings.\nA 10% movement in stainless steel prices would affect cost of sales by approximately \u00a32.8m."

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): - **[c1] Revenue growth (FY2025 to FY2026):** Consolidated revenue was £156,240k in FY2026 and £148,610k in FY2025, so growth was (£156,240k − £148,610k) ÷ £148,610k × 100 = £7,630k ÷ £148,610k × 100 = 5.1% (Financial Statements FY2026, Income Statement) [5]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): The same totals are supported by the segment analysis (Fluid Handling £74,890k/£71,240k, Precision Seals £41,260k/£39,880k, Distribution & Service £26,410k/£24,600k, Industrial Coatings £13,680k/£12,890k; totals £156,240k/£148,610k) (Financial Statements FY2026, Segment Analysis) [1]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): FY2026 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[13]`, comps=`['c1']`): 18) reports destination revenue of £98.4m UK, £39.2m Europe, £18.6m rest of world (2025: £96.2m, £36.9m, £15.5m), totaling £156.2m (2025: £148.6m), which is consistent with 5.1% growth on a rounded basis ((£156.2m − £148.6m) ÷ £148.6m × 100 = 5.1%) [13]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): 19) reports FY2025 destination revenue as UK £96.2m (2024: £91.6m), Europe £36.9m (2024: £33.2m), rest of world £15.5m (2024: £15.0m) [3]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[11]`, comps=`['c1']`): 1-3) states “Revenue grew 6.3% to £148.6m (2024: £139.8m)…” and “operating profit rose to £14.4m (2024: £12.1m)”, which is FY2024-to-FY2025 growth, not FY2025-to-FY2026 [11]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[7]`, comps=`['c1']`): 3-4) also states “Revenue grew 6.3% to £148.6m (2024: £139.8m)…” (FY2024-to-FY2025) [7]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[9]`, comps=`['c1']`): Q3 2026 Business Review (slide 5) discusses the Tarnwell variation and does not state FY2025-to-FY2026 revenue growth [9]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1, 5]`, comps=`['c2']`): - **[c2] Figure to one decimal place:** The revenue growth figure is 5.1% (one decimal place), as calculated above [1][5]. — _reason: _
- `not_answerable` (verifier=`abstention`, markers=`[]`, comps=`['c2']`): The sources assigned to this component do not state this figure: Procurement and Compliance Policy (p. — _reason: explicitly reported missing evidence for component_
- `supported` (verifier=`entailment`, markers=`[2]`, comps=`['c2']`): 7-8) covers delegation, tender criteria, and records retention, not revenue growth [2]; Internal Audit Report (p. — _reason: Evidence shows delegation, tender criteria, and records retention; no revenue growth._
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c2']`): 7-8) defines severity ratings, not revenue growth [4]; Supplier Agreement Revised 2026 (p. — _reason: _
- `supported` (verifier=`entailment`, markers=`[6]`, comps=`['c2']`): 4) contains general legal terms, not revenue growth [6]; Product Technical Specifications (p. — _reason: Evidence contains general legal terms; no revenue growth mentioned._
- `supported` (verifier=`entailment`, markers=`[8]`, comps=`['c2']`): 5) gives valve dimensions, not revenue growth [8]; Internal Audit Report (p. — _reason: Evidence gives valve dimensions; no revenue growth mentioned._
- `supported` (verifier=`entailment`, markers=`[10]`, comps=`['c2']`): 8) reports contract-register testing, not revenue growth [10]. — _reason: Evidence reports contract-register testing; no revenue growth mentioned._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - **Potential conflict in sources (reported, not resolved):** FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): 19) reports rest-of-world revenue £15.5m (2024: £15.0m) and destination totals implying £148.6m (2024: £139.8m) [3], while FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[11, 3]`, comps=`['c1']`): 1-3) reports revenue £148.6m (2024: £139.8m) and operating profit £12.1m (2024) [11]; the revenue totals are consistent across these passages, but the cited figures differ by context (destination/rest-of-world figures vs. operating-profit figure) [3][11]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - **Other sources (no FY2025-to-FY2026 revenue growth figure stated):** Product Technical Specifications (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[12]`, comps=`['c2']`): 7) covers revision history and spare parts [12]; FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[14]`, comps=`['c1']`): 4-5) covers market/operational review and does not state FY2025-to-FY2026 revenue growth [14]; Supplier Agreement Original 2023 (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[15]`, comps=`['c1']`): 3) covers charges and payment terms [15]; FY2026 Annual Report (p. — _reason: _
- `supported` (verifier=`entailment`, markers=`[16]`, comps=`['c2']`): 9) covers stainless-steel price risk [16]. — _reason: Evidence describes stainless-steel price movements and cost impact risk._

### Q07 (numerical · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `85152.04` (server `85132`) | ret `5226.01` | gen `60450.67` | ver `8107.0`
- **Tokens & Cost:** gen `7849/567` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2270/145` (`$0.0` `known_free_tier`) | ledger delta `14059`

**Submitted Prompt:**
```text
What was the FY2026 gross margin, and how many basis points did it move compared with FY2025?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 34.2%; down 93 bps

- **[c1] FY2026 gross margin:** The FY2026 Annual Report (Chair’s statement) states that gross margin declined to 34.2% (“Gross margin declined 93 basis points to 34.2%...”) [2]. The FY2026 Annual Report (Key performance indicators) reports gross margin of 34.2% for 2026 (2025: 35.1%) [7]. For different periods (not full-year FY2026), the Q3 2026 Business Review reports a 9M gross margin of 34.1% [5], and the 16 July 2026 Board Meeting Minutes report a six-month-to-June gross margin of 33.8% [1]. The FY2025 Annual Report reports FY2025 gross margin of 35.1% (2024: 34.0%) and gross profit of £52.1m [3], and it also states “gross margin was maintained at 35.1% only because surcharge mechanisms in the majority of customer contracts passed through approximately £4.1m of input cost increases” [9]; these FY2025 figures (£52.1m gross profit and £4.1m input cost increases passed through) are reported as stated in the sources [3][9].

- **[c2] Basis-point movement vs FY2025:** The FY2026 Annual Report states the movement as a 93-basis-point decline to 34.2% [2]. Based on the rounded margins reported in the sources, FY2025 was 35.1% and FY2026 was 34.2%, a difference of 0.9 percentage points (35.1% − 34.2% = 0.9 percentage points = 90 basis points) [3][7]; this 90-basis-point arithmetic difference from rounded figures is in tension with the 93-basis-point decline stated in the FY2026 Annual Report, and both are reported as stated [2][3][7]. Other basis-point figures in the sources refer to different comparisons/periods: the Q3 2026 Business Review reports −104 bps for 9M gross margin (prior-year period comparison) [5], and the Board Meeting Minutes report gross margin 120 basis points below budget for the six months to June (budget comparison, not FY2025) [1]. The Internal Audit Report pages provided do not state FY2026 gross margin or its basis-point movement versus FY2025 [4][8]. The Procurement and Compliance Policy pages provided do not state FY2026 gross margin or its basis-point movement versus FY2025 [6].
```

**Citations:**
- `[1]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 16 July 2026`, verified: `verified`): "2. Finance report. J. Peel presented the June management accounts. Revenue for the six months to June was 3.4% ahead of the prior year and gross margin was 33.8%, 120 basis points below budget. The shortfall was attribut"
- `[2]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[3]` `FY2025_Annual_Report.pdf` p.5–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "People\nAverage headcount was 1,226 (2024: 1,171) and closing headcount 1,238.\nVoluntary attrition was 11.2%.\nThe group recognised three trade unions at Sheffield and concluded a two-year pay agreement in July 2025 provid"
- `[4]` `Internal_Audit_Report_2026.pdf` p.6–7 (section: `None`, verified: `verified`): "5.1 The ERP migration completed in March 2026 created 14 duplicate vendor sub-accounts, three of which were used for trading in the period.\nAccess to the vendor master file is restricted to four users in finance; we foun"
- `[5]` `Q3_2026_Business_Review.pptx` p.3–3 (section: `Slide 3`, verified: `verified`): "## Slide 3\nTrading performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\nREVENUE (9M)\n\u00a3116.9m\n+6.1% vs prior year\nGROSS MARGIN\n34.1%\n\u2212104 bps\nOPERATING PROFIT (9M)\n\u00a39.8m\n\u22127.4%\nORDER INTAKE\n\u00a3124.6m\n+8.7%\nORD"
- `[6]` `Procurement_and_Compliance_Policy.pdf` p.2–3 (section: `None`, verified: `partial`): "Page 2 of 8\n4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.\n4."
- `[7]` `FY2026_Annual_Report.pdf` p.6–8 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "At 31 December 2026 the group had a \u00a340.0m committed facility maturing 31 March 2029, of which \u00a316.0m was undrawn.\nCovenants were tested and met throughout the year, with headroom of 1.4 times on the net debt to EBITDA c"
- `[8]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "10. Basis of severity ratings"
- `[9]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[2]`, comps=`['c1']`): - **[c1] FY2026 gross margin:** The FY2026 Annual Report (Chair’s statement) states that gross margin declined to 34.2% (“Gross margin declined 93 basis points to 34.2%...”) [2]. — _reason: Evidence states gross margin declined 93 bps to 34.2%._
- `supported` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): The FY2026 Annual Report (Key performance indicators) reports gross margin of 34.2% for 2026 (2025: 35.1%) [7]. — _reason: KPI table shows gross margin 34.2% (2026) and 35.1% (2025)._
- `unsupported` (verifier=`lexical`, markers=`[5, 1]`, comps=`['c1']`): For different periods (not full-year FY2026), the Q3 2026 Business Review reports a 9M gross margin of 34.1% [5], and the 16 July 2026 Board Meeting Minutes report a six-month-to-June gross margin of 33.8% [1]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[3, 9]`, comps=`['c1']`): The FY2025 Annual Report reports FY2025 gross margin of 35.1% (2024: 34.0%) and gross profit of £52.1m [3], and it also states “gross margin was maintained at 35.1% only because surcharge mechanisms in the majority of customer contracts passed through approximately £4.1m of input cost increases” [9]; these FY2025 figures (£52.1m gross profit and £4.1m input cost increases passed through) are reported as stated in the sources [3][9]. — _reason: Both cited passages match the stated FY2025 figures and quote._
- `supported` (verifier=`entailment`, markers=`[2]`, comps=`['c2']`): - **[c2] Basis-point movement vs FY2025:** The FY2026 Annual Report states the movement as a 93-basis-point decline to 34.2% [2]. — _reason: Evidence explicitly states a 93-basis-point decline to 34.2%._
- `unsupported` (verifier=`lexical`, markers=`[3, 7, 2]`, comps=`['c1', 'c2']`): Based on the rounded margins reported in the sources, FY2025 was 35.1% and FY2026 was 34.2%, a difference of 0.9 percentage points (35.1% − 34.2% = 0.9 percentage points = 90 basis points) [3][7]; this 90-basis-point arithmetic difference from rounded figures is in tension with the 93-basis-point decline stated in the FY2026 Annual Report, and both are reported as stated [2][3][7]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[5, 1]`, comps=`['c1', 'c2']`): Other basis-point figures in the sources refer to different comparisons/periods: the Q3 2026 Business Review reports −104 bps for 9M gross margin (prior-year period comparison) [5], and the Board Meeting Minutes report gross margin 120 basis points below budget for the six months to June (budget comparison, not FY2025) [1]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[4, 8]`, comps=`['c2', 'c1']`): The Internal Audit Report pages provided do not state FY2026 gross margin or its basis-point movement versus FY2025 [4][8]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[6]`, comps=`['c2', 'c1']`): The Procurement and Compliance Policy pages provided do not state FY2026 gross margin or its basis-point movement versus FY2025 [6]. — _reason: _

### Q08 (numerical · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `82948.07` (server `82928`) | ret `2102.93` | gen `41968.43` | ver `8741.0`
- **Tokens & Cost:** gen `10822/283` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2677/129` (`$0.0` `known_free_tier`) | ledger delta `13911`

**Submitted Prompt:**
```text
Using the financial statements workbook, calculate inventory days at 31 December 2026 (inventory divided by cost of sales, multiplied by 365). State the result to one decimal place.

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 67.2 days

- **Inventory (workbook):** Financial_Statements_FY2026.xlsx (Sheet: Balance Sheet) reports inventories at 31 December 2026 as £18,940k: `| Inventories | 18940 | 17260 | 16880 |  |  |` [11].
- **Workbook limitation:** The provided Financial_Statements_FY2026.xlsx sheets do not include cost of sales. The Balance Sheet contains balance-sheet line items [11], and the Segment Analysis contains revenue/operating profit only: `| Segment | Revenue FY2026 | Revenue FY2025 | Operating profit FY2026 | Operating profit FY2025 |` [20]. Therefore, cost of sales cannot be taken from the provided workbook sheets alone [11][20].
- **Cost of sales (used for calculation):** FY2026 Annual Report (page 5-6, Summary income statement) reports FY2026 cost of sales as £102,880k: `Cost of sales (102,880) (96,470) +6.6%` [6].
- **Calculation (inventory / cost of sales × 365):** 18,940 / 102,880 × 365 = 67.195... = **67.2 days** (to one decimal place) [6][11].
```

**Citations:**
- `[6]` `FY2026_Annual_Report.pdf` p.5–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 5 of 20\nFinancial review\nRevenue increased 5.1% to \u00a3156.2m.\nCost of sales rose 6.6% to \u00a3102.9m, reflecting volume growth, the mix shift toward"
- `[11]` `Financial_Statements_FY2026.xlsx` p.1–2 (section: `Sheet: Balance Sheet`, verified: `verified`): "## Sheet: Balance Sheet\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated balance sheet |  |  |  |  |  |\n| As at 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Line item | "
- `[20]` `Financial_Statements_FY2026.xlsx` p.2–3 (section: `Sheet: Segment Analysis`, verified: `partial`): "## Sheet: Segment Analysis\n| Kestrelvale Manufacturing Ltd |  |  |  |  |\n| --- | --- | --- | --- | --- |\n| Operating segments |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |\n| Segment | Revenue FY2026 | "

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): - **Inventory (workbook):** Financial_Statements_FY2026.xlsx (Sheet: Balance Sheet) reports inventories at 31 December 2026 as £18,940k: `| Inventories | 18940 | 17260 | 16880 |  |  |` [11]. — _reason: Balance Sheet shows inventories 18940 at 31 Dec 2026._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - **Workbook limitation:** The provided Financial_Statements_FY2026.xlsx sheets do not include cost of sales. — _reason: _
- `supported` (verifier=`entailment`, markers=`[11, 20]`, comps=`['c1']`): The Balance Sheet contains balance-sheet line items [11], and the Segment Analysis contains revenue/operating profit only: `| Segment | Revenue FY2026 | Revenue FY2025 | Operating profit FY2026 | Operating profit FY2025 |` [20]. — _reason: Balance Sheet has balance items; Segment Analysis shows revenue/operating profit only._
- `supported` (verifier=`entailment`, markers=`[11, 20]`, comps=`['c1']`): Therefore, cost of sales cannot be taken from the provided workbook sheets alone [11][20]. — _reason: Neither cited sheet includes cost of sales._
- `supported` (verifier=`entailment`, markers=`[6]`, comps=`['c1']`): - **Cost of sales (used for calculation):** FY2026 Annual Report (page 5-6, Summary income statement) reports FY2026 cost of sales as £102,880k: `Cost of sales (102,880) (96,470) +6.6%` [6]. — _reason: Page 5 summary income statement reports cost of sales (102,880)._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - **Calculation (inventory / cost of sales × 365):** 18,940 / 102,880 × 365 = 67.195... — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[6, 11]`, comps=`['c1']`): = **67.2 days** (to one decimal place) [6][11]. — _reason: _

### Q09 (numerical · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `130920.58` (server `130887`) | ret `4881.77` | gen `87182.42` | ver `29832.0`
- **Tokens & Cost:** gen `8402/1221` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `6080/526` (`$0.0` `known_free_tier`) | ledger delta `19246`

**Submitted Prompt:**
```text
How much volume rebate was Kestrelvale entitled to from Tarnwell Polymers for the 2026 contract year, and what rate produced it?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: £179,400 at 1.0%

- **[c1] Volume rebate (2026 contract year):** The Internal Audit Report states: “Under the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced value above £15.0m. At 30 September 2026 the invoiced value was £17.94m on an annualised basis and no rebate had been accrued in the management accounts. The expected rebate is £179,400.” [11] It also states: “The full-year rebate of £179,400 has been recognised in the draft 2026 financial statements.” [11] The revised agreement states: “The revised rebate applies to the Contract Year commencing 1 March 2026 and to each subsequent Contract Year.” [15] Calculation (from cited figures): £17,940,000 × 1.0% = £179,400 [11].
- **[c1] Supporting/limiting evidence (required sources):** The original agreement shows a “Volume rebate” heading but the provided excerpt does not state the rebate amount [1]. The original agreement (Schedule 4) states: “The rebate is calculated on the aggregate Charges invoiced in the Contract Year, excluding value added tax, credit notes and freight.” and “The Supplier shall provide a statement within 30 days of the Contract Year end.” but does not state a rate or amount [3]. The FY2026 workbook (Supplier Spend) shows Tarnwell Polymers Ltd FY2026 spend of £17,940k (category “Polymer seals and valve bodies”) [5]. The Internal Audit Report (p. 3) discusses the Tarnwell contract’s estimated five-year value and benchmarking but does not state the 2026 contract-year rebate amount [7]. The FY2026 Annual Report states the revised agreement “introduces tiered volume rebates” but does not state the 2026 contract-year rebate amount [9].

- **[c2] Rate that produced it:** The Internal Audit Report states the rebate is “1.0 per cent of annual invoiced value above £15.0m” for the Contract Year ending 28 February 2027 [11]. The revised agreement (Schedule A) states: “Where the aggregate Charges invoiced in a Contract Year equal or exceed £15,000,000, the Supplier shall pay to the Customer a rebate calculated in accordance with the table below…” with “At least £15,000,000 but less than £20,000,000 | 1.0 per cent” and clarifies: “The rebate is calculated on invoiced value excluding value added tax, credit notes and freight, and applies to the whole of the invoiced value in the Contract Year, not only to the portion above the threshold.” [12]. The Q3 2026 Business Review states: “Tiered rebate now 1.0% to 2.0% above £15.0m of annual spend” [10]. These sources conflict in wording: [10] describes the rebate as “above £15.0m of annual spend,” while [12] states it applies to “the whole of the invoiced value in the Contract Year, not only to the portion above the threshold,” and [11] applies 1.0% to annual invoiced value (£17.94m) yielding £179,400 [10][11][12].
- **[c2] Required sources with no rate stated:** The Internal Audit Report (p. 6-7) covers ERP migration/controls and does not state the rebate rate [2]. The FY2025 Annual Report (p. 19) reports “Deferred tax of £340,000 was recognised in the year…” and does not state the rebate rate [4]. The Procurement and Compliance Policy states policy purpose/obligations and does not state the rebate rate [6]. The Product Technical Specifications report valve parameters and do not state the rebate rate [8].

**Reported source contradictions (as provided):**
- Statement timing/days: Original Agreement Schedule 4 states “The Supplier shall provide a statement within 30 days of the Contract Year end.” [3] Revised Agreement Schedule A states “The rebate is payable within 60 days of the end of the Contract Year.” [12] (30 days vs 60 days; different documents/obligations) [3][12].
- Money figures (£340,000 vs £000): FY2025 Annual Report states “Deferred tax of £340,000 was recognised in the year…” [4]. The FY2026 workbook Supplier Spend sheet shows Tarnwell spend £17,940k and does not show a £340,000 or £000 deferred-tax figure; the “Share of cost of sales” cells are blank in the provided excerpt [5]. The sources do not establish these as the same item [4][5].
- Money figures (£340,000 vs £179,400): FY2025 Annual Report states deferred tax of £340,000 [4]. The Internal Audit Report states an expected/full-year rebate of £179,400 [11]. These are different items (deferred tax vs rebate), not conflicting values for the same rebate amount [4][11].

**Not stated / limits:** The provided sources do not state a supplier-issued rebate statement amount for the Contract Year commencing 1 March 2026; the amount above is the expected/recognised rebate based on annualised invoiced value and the revised agreement terms [3][11][12]. The original agreement excerpt does not show the original rebate rate table [1][3]. Product Technical Specifications, Procurement and Compliance Policy, and FY2025 Annual Report operational/tax sections do not determine the 2026 contract-year rebate [2][4][6][8][13][14][16].
```

**Citations:**
- `[1]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "8. Volume rebate Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267 Page 3 of 8"
- `[2]` `Internal_Audit_Report_2026.pdf` p.6–7 (section: `None`, verified: `verified`): "5.1 The ERP migration completed in March 2026 created 14 duplicate vendor sub-accounts, three of which were used for trading in the period.\nAccess to the vendor master file is restricted to four users in finance; we foun"
- `[3]` `Supplier_Agreement_Original_2023.pdf` p.6–7 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "The quality target is not more than 250 defective parts per million.\n3  The Supplier shall submit a corrective action plan within ten Business Days of a written request following any month in which either target is misse"
- `[4]` `FY2025_Annual_Report.pdf` p.19–19 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The effective tax rate of 26.8% (2024: 23.5%) exceeds the headline rate principally because of disallowed expenditure and the phased withdrawal of the super-deduction.\nDeferred tax of \u00a3340,000 was recognised in the year,"
- `[5]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[6]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "1.1 This policy sets out the minimum standards that apply to the purchase of goods and services by Kestrelvale Manufacturing Ltd and its subsidiaries.\nIt exists to ensure that the group obtains value for money, manages s"
- `[7]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[8]` `Product_Technical_Specifications.pdf` p.3–3 (section: `None`, verified: `verified`): "Parameter KV-440 KV-440X\nMaximum allowable working pressure 25 bar 40 bar\nTemperature range 20 to 120 \u00b0C 30 to 150 \u00b0C\nLeakage class (ISO 5208) Rate A (zero leakage) Rate A (zero leakage)\nDesign cycles 50,000 100,000\nCv a"
- `[9]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[10]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[11]` `Internal_Audit_Report_2026.pdf` p.3–4 (section: `None`, verified: `verified`): "Owner: Tomasz Wieczorek.\nDue: 30 April 2027.\nF-02 \u2014 FY2026 rebate not accrued (Medium) Condition.\nUnder the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced va"
- `[12]` `Supplier_Agreement_Revised_2026.docx` p.4–4 (section: `Schedule A — Restated clause 8.2 and rebate table`, verified: `verified`): "## Schedule A \u2014 Restated clause 8.2 and rebate table\n\u201c8.2 Where the aggregate Charges invoiced in a Contract Year equal or exceed \u00a315,000,000, the Supplier shall pay to the Customer a rebate calculated in accordance with"
- `[13]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[14]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The effective tax rate was 25.0% (2025: 26.8%).\nThe reduction reflects the full-year effect of the increased capital allowances claim on the machining investment and a \u00a30.2m deferred tax credit on the ERP intangible."
- `[15]` `Supplier_Agreement_Revised_2026.docx` p.2–2 (section: `4. Rebate`, verified: `verified`): "## 4. Rebate\n4.1 Clause 8.2 of the Original Agreement and Schedule 4 are deleted and replaced with the provisions set out in Schedule A to this Deed.\n4.2 The revised rebate applies to the Contract Year commencing 1 March"
- `[16]` `Supplier_Agreement_Original_2023.pdf` p.6–6 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267\nSchedule 1 \u2014 Products\n| Product code | Description | Material | Nominal bore |\n| --- | --- | --- | --- |\n| TAR-SEAL-220-25 | PS-"

**Claim Verification:**
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - **[c1] Volume rebate (2026 contract year):** The Internal Audit Report states: “Under the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced value above £15.0m. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): At 30 September 2026 the invoiced value was £17.94m on an annualised basis and no rebate had been accrued in the management accounts. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[11, 15]`, comps=`['c1']`): The expected rebate is £179,400.” [11] It also states: “The full-year rebate of £179,400 has been recognised in the draft 2026 financial statements.” [11] The revised agreement states: “The revised rebate applies to the Contract Year commencing 1 March 2026 and to each subsequent Contract Year.” [15] Calculation (from cited figures): £17,940,000 × 1.0% = £179,400 [11]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - **[c1] Supporting/limiting evidence (required sources):** The original agreement shows a “Volume rebate” heading but the provided excerpt does not state the rebate amount [1]. — _reason: Evidence shows 'Volume rebate' heading and no rebate amount._
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): The original agreement (Schedule 4) states: “The rebate is calculated on the aggregate Charges invoiced in the Contract Year, excluding value added tax, credit notes and freight.” and “The Supplier shall provide a statement within 30 days of the Contract Year end.” but does not state a rate or amount [3]. — _reason: Both quoted sentences appear; no rate or amount stated._
- `supported` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): The FY2026 workbook (Supplier Spend) shows Tarnwell Polymers Ltd FY2026 spend of £17,940k (category “Polymer seals and valve bodies”) [5]. — _reason: Evidence shows Tarnwell spend £17,940k, polymer seals category._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): The Internal Audit Report (p. — _reason: _
- `supported` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): 3) discusses the Tarnwell contract’s estimated five-year value and benchmarking but does not state the 2026 contract-year rebate amount [7]. — _reason: Discusses five-year value and competitiveness; no 2026 rebate amount._
- `supported` (verifier=`entailment`, markers=`[9]`, comps=`['c1']`): The FY2026 Annual Report states the revised agreement “introduces tiered volume rebates” but does not state the 2026 contract-year rebate amount [9]. — _reason: States tiered volume rebates introduced; no 2026 rebate amount._
- `unsupported` (verifier=`lexical`, markers=`[11]`, comps=`['c2']`): - **[c2] Rate that produced it:** The Internal Audit Report states the rebate is “1.0 per cent of annual invoiced value above £15.0m” for the Contract Year ending 28 February 2027 [11]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[12]`, comps=`['c1']`): The revised agreement (Schedule A) states: “Where the aggregate Charges invoiced in a Contract Year equal or exceed £15,000,000, the Supplier shall pay to the Customer a rebate calculated in accordance with the table below…” with “At least £15,000,000 but less than £20,000,000 | 1.0 per cent” and clarifies: “The rebate is calculated on invoiced value excluding value added tax, credit notes and freight, and applies to the whole of the invoiced value in the Contract Year, not only to the portion above the threshold.” [12]. — _reason: Quoted clause, table, and clarification match evidence exactly._
- `unsupported` (verifier=`lexical`, markers=`[10]`, comps=`['c1']`): The Q3 2026 Business Review states: “Tiered rebate now 1.0% to 2.0% above £15.0m of annual spend” [10]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[10, 12, 11]`, comps=`['c1', 'c2']`): These sources conflict in wording: [10] describes the rebate as “above £15.0m of annual spend,” while [12] states it applies to “the whole of the invoiced value in the Contract Year, not only to the portion above the threshold,” and [11] applies 1.0% to annual invoiced value (£17.94m) yielding £179,400 [10][11][12]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): - **[c2] Required sources with no rate stated:** The Internal Audit Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c2']`): 6-7) covers ERP migration/controls and does not state the rebate rate [2]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): The FY2025 Annual Report (p. — _reason: _
- `supported` (verifier=`entailment`, markers=`[4]`, comps=`['c2']`): 19) reports “Deferred tax of £340,000 was recognised in the year…” and does not state the rebate rate [4]. — _reason: Deferred tax £340,000 stated; no rebate rate mentioned._
- `supported` (verifier=`entailment`, markers=`[6]`, comps=`['c2']`): The Procurement and Compliance Policy states policy purpose/obligations and does not state the rebate rate [6]. — _reason: Policy purpose/obligations stated; no rebate rate mentioned._
- `supported` (verifier=`entailment`, markers=`[8]`, comps=`['c2']`): The Product Technical Specifications report valve parameters and do not state the rebate rate [8]. — _reason: Valve parameters reported; no rebate rate mentioned._
- `supported` (verifier=`entailment`, markers=`[3, 12]`, comps=`['c1']`): - Statement timing/days: Original Agreement Schedule 4 states “The Supplier shall provide a statement within 30 days of the Contract Year end.” [3] Revised Agreement Schedule A states “The rebate is payable within 60 days of the end of the Contract Year.” [12] (30 days vs 60 days; different documents/obligations) [3][12]. — _reason: Evidence shows 30-day statement and 60-day payment obligations._
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c2']`): - Money figures (£340,000 vs £000): FY2025 Annual Report states “Deferred tax of £340,000 was recognised in the year…” [4]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): The FY2026 workbook Supplier Spend sheet shows Tarnwell spend £17,940k and does not show a £340,000 or £000 deferred-tax figure; the “Share of cost of sales” cells are blank in the provided excerpt [5]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[4, 5]`, comps=`['c1']`): The sources do not establish these as the same item [4][5]. — _reason: Deferred tax and supplier spend are unrelated; not same item._
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c2']`): - Money figures (£340,000 vs £179,400): FY2025 Annual Report states deferred tax of £340,000 [4]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): The Internal Audit Report states an expected/full-year rebate of £179,400 [11]. — _reason: Evidence states expected and full-year rebate of £179,400._
- `supported` (verifier=`entailment`, markers=`[4, 11]`, comps=`['c1']`): These are different items (deferred tax vs rebate), not conflicting values for the same rebate amount [4][11]. — _reason: Evidence shows deferred tax £340,000 and rebate £179,400 as different items._
- `supported` (verifier=`entailment`, markers=`[3, 11, 12]`, comps=`['c1']`): **Not stated / limits:** The provided sources do not state a supplier-issued rebate statement amount for the Contract Year commencing 1 March 2026; the amount above is the expected/recognised rebate based on annualised invoiced value and the revised agreement terms [3][11][12]. — _reason: No supplier-issued statement amount shown; rebate is expected from annualised value._
- `supported` (verifier=`entailment`, markers=`[1, 3]`, comps=`['c1']`): The original agreement excerpt does not show the original rebate rate table [1][3]. — _reason: Excerpts show rebate clause headings/rules but no original rebate rate table._
- `supported` (verifier=`entailment`, markers=`[2, 4, 6, 8, 13, 14, 16]`, comps=`['c2']`): Product Technical Specifications, Procurement and Compliance Policy, and FY2025 Annual Report operational/tax sections do not determine the 2026 contract-year rebate [2][4][6][8][13][14][16]. — _reason: Cited sections cover specs, policy, tax/operations, not 2026 rebate determination._

### Q10 (numerical · hard)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `146724.09` (server `146687`) | ret `5897.21` | gen `94209.37` | ver `24247.0`
- **Tokens & Cost:** gen `9765/1666` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `5418/62` (`$0.0` `known_free_tier`) | ledger delta `20589`

**Submitted Prompt:**
```text
What share of FY2026 cost of sales did Tarnwell Polymers represent, and what was the combined share of the two largest suppliers?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Tarnwell 17.4%; top two 38.2%

**[c1] Tarnwell share of FY2026 cost of sales (Kestrelvale Group)**
- FY2026 Annual Report (p. 9, Principal risks and uncertainties) states: “Tarnwell Polymers Ltd supplied 17.4% of the group's cost of sales in 2026.” [4]
- Financial_Statements_FY2026.xlsx (Sheet: Supplier Spend, “Year ended 31 December 2026 · £000”) shows Tarnwell spend: “| Tarnwell Polymers Ltd | Polymer seals and valve bodies | 17940 |  | 45 days | 18 Jun 2026 |” [1]. The sheet also shows “| Total |  |  |  |  | Formula: sum of supplier spend; reconciles to cost of sales |” and “|  |  |  |  |  | Formula: total spend divided by cost of sales |” (share column not populated in the provided excerpt) [1].
- FY2026 Annual Report (p. 14, Consolidated income statement) shows: “Cost of sales (102,880) (96,470)” [6]. Calculation (using £000 figures): 17,940 ÷ 102,880 × 100 = 17.44%, i.e. 17.4% (rounded), consistent with the stated 17.4% [1][4][6].
- FY2025 Annual Report (p. 11-12, Directors’ report) does not state Tarnwell’s FY2026 cost-of-sales share; it states: “Negotiations to extend the Tarnwell Polymers Ltd supply agreement beyond February 2028 were at an advanced stage at the date of this report.” [2]
- Q3 2026 Business Review (Slide 7) does not state a FY2026 cost-of-sales share; it states: “Tarnwell Polymers invoiced £4.48m in the quarter.” [8]

**[c2] Combined share of the two largest suppliers by FY2026 spend**
- Financial_Statements_FY2026.xlsx (Sheet: Supplier Spend) shows the two largest FY2026 spends as Aalton Steel Group and Tarnwell Polymers Ltd: “| Aalton Steel Group | Stainless bar and plate | 21360 |  | 60 days | 07 Nov 2025 |” and “| Tarnwell Polymers Ltd | Polymer seals and valve bodies | 17940 |  | 45 days | 18 Jun 2026 |” [1]. Other listed spends are: “| Brightwell Logistics Ltd | Warehousing and transport | 9480 |  | 30 days | 22 Jan 2026 |”, “| Kensington Elastomers Ltd | FKM and FFKM compounds | 6220 |  | 45 days | 14 Apr 2026 |”, and “| All other suppliers (aggregated) | Indirect and consumables | 47880 |  | varies | n/a |” [1].
- Calculation (using £000 figures from the sheet): total spend = 17,940 + 21,360 + 9,480 + 6,220 + 47,880 = 102,880; two largest combined = 21,360 + 17,940 = 39,300; combined share = 39,300 ÷ 102,880 × 100 = 38.20% (38.2% rounded) [1]. This uses the sheet’s stated basis: “Formula: sum of supplier spend; reconciles to cost of sales” [1], and is consistent with FY2026 cost of sales “Cost of sales (102,880) (96,470)” [6].
- The other sources assigned to this component do not state this combined share: FY2025 Annual Report (p. 7-9) reports KPIs/risks, not supplier spend shares (“On-time delivery 94.6% 95.9% 96.0%”) [3]; Internal Audit Report (p. 4-5) reports control findings, not supplier spend shares (“A duplicate payment of £38,400 was made to Brightwell Logistics Ltd in August 2026 for the same invoice number submitted under two different purchase orders.”) [5]; Procurement and Compliance Policy (p. 1-2) is policy control text (“Procurement and Compliance Policy PRO-PR-004 · Version 4.2 · Effective 1 January 2026”) [7]; Procurement and Compliance Policy (p. 2) defines estimated annual value (“3.3 “Estimated annual value” means the greater of the forecast twelve-month spend and the average annual spend over the preceding three years.”) [9].

**Conflicting figures reported in sources (reported, not resolved; different items/measures)**
- FY2025 Annual Report (p. 11-12) states: “The group expects to recover the majority of the £0.4m cost through insurance and has notified its insurer.” [2] FY2026 Annual Report (p. 13-15) states: “The group recognised £179,400 in cost of sales for the year.” [6] These are different amounts for different items (storm cost vs rebate recognition), not the same figure [2][6].
- FY2025 Annual Report (p. 11-12) states the £0.4m storm cost [2]. FY2026 Annual Report (p. 1-3) states: “Revenue rose 5.1% to £156.2m, but operating profit fell to £13.6m (2025: £14.4m) as the group absorbed a weaker product mix in the second half and the cost of remediating procurement controls.” [10] These are different amounts for different items [2][10].
- FY2026 Annual Report (p. 13-15) states: “The revised agreement with Tarnwell Polymers Ltd introduces tiered rebates of 1.0% to 2.0% above £15.0m of annual invoiced value.” [6] Q3 2026 Business Review (Slide 7) states: “Tarnwell Polymers invoiced £4.48m in the quarter.” [8] These are different measures (annual threshold vs quarterly invoiced amount), not conflicting values for the same measure [6][8].

**Other relevant sources (no FY2026 cost-of-sales share stated)**
- FY2026 Annual Report (p. 9-12) covers governance/going concern: “The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.” [11]
- Supplier Agreement Original 2023 (p. 1-2) sets contract term: “Term 1 March 2023 to 28 February 2028” [12].
- Supplier Agreement Original 2023 (p. 6-7, Schedule 3/4 context) sets service-credit terms: “Where on-time delivery in a calendar quarter is below 95 per cent, the Supplier shall credit the Customer with 1.5 per cent of the Charges invoiced in that quarter.” [13]
- Supplier Agreement Revised 2026 (p. 1, Variation Deed) states: “Dated 18 June 2026” [14].
- Supplier Agreement Revised 2026 (p. 1, Recitals) states: “The Original Agreement expires on 28 February 2028.” [15]
- Procurement and Compliance Policy (p. 4) states: “Supplier payment terms must not exceed 60 days from a valid invoice, and must be no longer than the terms offered to the group's customers on comparable transactions.” [16]
```

**Citations:**
- `[1]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[2]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"
- `[3]` `FY2025_Annual_Report.pdf` p.7–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Segment profit is stated before central costs, which comprise group functions, board costs and share-based payments.\nSegment assets and liabilities are not reported to the chief operating decision maker and are therefore"
- `[4]` `FY2026_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Tarnwell Polymers Ltd supplied 17.4% of the group's cost of sales in 2026.\nThe revised agreement to 2031 reduces contractual uncertainty but does not remove operational dependence.\nDual-tooling now covers 61% of critical"
- `[5]` `Internal_Audit_Report_2026.pdf` p.4–5 (section: `None`, verified: `verified`): "The revised cap of \u00a3750,000 is compliant.\nA review of the remaining critical-component contracts will be completed by 31 March 2027.\nOwner: Tomasz Wieczorek.\nDue: 31 March 2027.\nInternal Audit Report \u2014 Procurement and Su"
- `[6]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[7]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[8]` `Q3_2026_Business_Review.pptx` p.7–7 (section: `Slide 7`, verified: `verified`): "## Slide 7\nDelivery and quality\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 On-time delivery 94.2% in Q3 (target 96%, contractual floor 95%)\n\u2022 Customer defects 310 PPM in Q3 (target \u2264 250)\n\u2022 Two expedited a"
- `[9]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "3.1 \u201cContract\u201d means any agreement, purchase order or standing arrangement under which the group becomes liable to pay a supplier, including renewals and extensions.\n3.2 \u201cCritical component\u201d means a component listed in A"
- `[10]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[11]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[12]` `Supplier_Agreement_Original_2023.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nFramework Supply Agreement Dated 1 March 2023\n| Reference | Framework Supply Agreement \u2014 Tarnwell Polymers Ltd |\n| --- | --- |\n| Supplier | Tarnwell Polymers Ltd |\n| Supplier number | SUP-00"
- `[13]` `Supplier_Agreement_Original_2023.pdf` p.6–7 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "The quality target is not more than 250 defective parts per million.\n3  The Supplier shall submit a corrective action plan within ten Business Days of a written request following any month in which either target is misse"
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[15]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `Recitals`, verified: `verified`): "## Recitals\n(A) The parties entered into a Framework Supply Agreement dated 1 March 2023 (the \u201cOriginal Agreement\u201d) under which the Supplier supplies polymer seals and valve bodies to the Customer.\n(B) The Original Agree"
- `[16]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "6.1 All contracts must be in writing and must include the group's standard terms on payment, termination, audit, anti-bribery, confidentiality, data protection and governing law, or an approved deviation recorded under c"

**Claim Verification:**
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): **[c1] Tarnwell share of FY2026 cost of sales (Kestrelvale Group)** — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - FY2026 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c1']`): 9, Principal risks and uncertainties) states: “Tarnwell Polymers Ltd supplied 17.4% of the group's cost of sales in 2026.” [4] — _reason: _
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1', 'c2']`): - Financial_Statements_FY2026.xlsx (Sheet: Supplier Spend, “Year ended 31 December 2026 · £000”) shows Tarnwell spend: “| Tarnwell Polymers Ltd | Polymer seals and valve bodies | 17940 |  | 45 days | 18 Jun 2026 |” [1]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1', 'c2']`): The sheet also shows “| Total |  |  |  |  | Formula: sum of supplier spend; reconciles to cost of sales |” and “|  |  |  |  |  | Formula: total spend divided by cost of sales |” (share column not populated in the provided excerpt) [1]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - FY2026 Annual Report (p. — _reason: _
- `error` (verifier=`entailment`, markers=`[6]`, comps=`['c1']`): 14, Consolidated income statement) shows: “Cost of sales (102,880) (96,470)” [6]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[1, 4, 6]`, comps=`['c1']`): Calculation (using £000 figures): 17,940 ÷ 102,880 × 100 = 17.44%, i.e. 17.4% (rounded), consistent with the stated 17.4% [1][4][6]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): - FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c1']`): 11-12, Directors’ report) does not state Tarnwell’s FY2026 cost-of-sales share; it states: “Negotiations to extend the Tarnwell Polymers Ltd supply agreement beyond February 2028 were at an advanced stage at the date of this report.” [2] — _reason: _
- `error` (verifier=`entailment`, markers=`[8]`, comps=`['c1']`): - Q3 2026 Business Review (Slide 7) does not state a FY2026 cost-of-sales share; it states: “Tarnwell Polymers invoiced £4.48m in the quarter.” [8] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): **[c2] Combined share of the two largest suppliers by FY2026 spend** — _reason: _
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c2', 'c1']`): - Financial_Statements_FY2026.xlsx (Sheet: Supplier Spend) shows the two largest FY2026 spends as Aalton Steel Group and Tarnwell Polymers Ltd: “| Aalton Steel Group | Stainless bar and plate | 21360 |  | 60 days | 07 Nov 2025 |” and “| Tarnwell Polymers Ltd | Polymer seals and valve bodies | 17940 |  | 45 days | 18 Jun 2026 |” [1]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c2']`): Other listed spends are: “| Brightwell Logistics Ltd | Warehousing and transport | 9480 |  | 30 days | 22 Jan 2026 |”, “| Kensington Elastomers Ltd | FKM and FFKM compounds | 6220 |  | 45 days | 14 Apr 2026 |”, and “| All other suppliers (aggregated) | Indirect and consumables | 47880 |  | varies | n/a |” [1]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c2']`): - Calculation (using £000 figures from the sheet): total spend = 17,940 + 21,360 + 9,480 + 6,220 + 47,880 = 102,880; two largest combined = 21,360 + 17,940 = 39,300; combined share = 39,300 ÷ 102,880 × 100 = 38.20% (38.2% rounded) [1]. — _reason: _
- `error` (verifier=`entailment`, markers=`[1, 6]`, comps=`['c1', 'c2']`): This uses the sheet’s stated basis: “Formula: sum of supplier spend; reconciles to cost of sales” [1], and is consistent with FY2026 cost of sales “Cost of sales (102,880) (96,470)” [6]. — _reason: verification timed out after 20s_
- `not_answerable` (verifier=`abstention`, markers=`[]`, comps=`['c2']`): - The other sources assigned to this component do not state this combined share: FY2025 Annual Report (p. — _reason: explicitly reported missing evidence for component_
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c2']`): 7-9) reports KPIs/risks, not supplier spend shares (“On-time delivery 94.6% 95.9% 96.0%”) [3]; Internal Audit Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c2']`): 4-5) reports control findings, not supplier spend shares (“A duplicate payment of £38,400 was made to Brightwell Logistics Ltd in August 2026 for the same invoice number submitted under two different purchase orders.”) [5]; Procurement and Compliance Policy (p. — _reason: _
- `error` (verifier=`entailment`, markers=`[7]`, comps=`['c2']`): 1-2) is policy control text (“Procurement and Compliance Policy PRO-PR-004 · Version 4.2 · Effective 1 January 2026”) [7]; Procurement and Compliance Policy (p. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[9]`, comps=`['c2']`): 2) defines estimated annual value (“3.3 “Estimated annual value” means the greater of the forecast twelve-month spend and the average annual spend over the preceding three years.”) [9]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): **Conflicting figures reported in sources (reported, not resolved; different items/measures)** — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): - FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c1']`): 11-12) states: “The group expects to recover the majority of the £0.4m cost through insurance and has notified its insurer.” [2] FY2026 Annual Report (p. — _reason: _
- `error` (verifier=`entailment`, markers=`[6, 2]`, comps=`['c1']`): 13-15) states: “The group recognised £179,400 in cost of sales for the year.” [6] These are different amounts for different items (storm cost vs rebate recognition), not the same figure [2][6]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): - FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c1']`): 11-12) states the £0.4m storm cost [2]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): FY2026 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[10, 2]`, comps=`['c1']`): 1-3) states: “Revenue rose 5.1% to £156.2m, but operating profit fell to £13.6m (2025: £14.4m) as the group absorbed a weaker product mix in the second half and the cost of remediating procurement controls.” [10] These are different amounts for different items [2][10]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - FY2026 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[6, 8]`, comps=`['c1']`): 13-15) states: “The revised agreement with Tarnwell Polymers Ltd introduces tiered rebates of 1.0% to 2.0% above £15.0m of annual invoiced value.” [6] Q3 2026 Business Review (Slide 7) states: “Tarnwell Polymers invoiced £4.48m in the quarter.” [8] These are different measures (annual threshold vs quarterly invoiced amount), not conflicting values for the same measure [6][8]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): **Other relevant sources (no FY2026 cost-of-sales share stated)** — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - FY2026 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[11]`, comps=`['c2']`): 9-12) covers governance/going concern: “The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.” [11] — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): - Supplier Agreement Original 2023 (p. — _reason: _
- `error` (verifier=`entailment`, markers=`[12]`, comps=`['c1']`): 1-2) sets contract term: “Term 1 March 2023 to 28 February 2028” [12]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): - Supplier Agreement Original 2023 (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[13]`, comps=`['c2']`): 6-7, Schedule 3/4 context) sets service-credit terms: “Where on-time delivery in a calendar quarter is below 95 per cent, the Supplier shall credit the Customer with 1.5 per cent of the Charges invoiced in that quarter.” [13] — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): - Supplier Agreement Revised 2026 (p. — _reason: _
- `error` (verifier=`entailment`, markers=`[14]`, comps=`['c1']`): 1, Variation Deed) states: “Dated 18 June 2026” [14]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): - Supplier Agreement Revised 2026 (p. — _reason: _
- `supported` (verifier=`entailment`, markers=`[15]`, comps=`['c2']`): 1, Recitals) states: “The Original Agreement expires on 28 February 2028.” [15] — _reason: Recital (B) states the exact expiration date._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): - Procurement and Compliance Policy (p. — _reason: _
- `supported` (verifier=`entailment`, markers=`[16]`, comps=`['c1', 'c2']`): 4) states: “Supplier payment terms must not exceed 60 days from a valid invoice, and must be no longer than the terms offered to the group's customers on comparable transactions.” [16] — _reason: Clause 6.3 matches the payment terms exactly._

### Q11 (multi_document · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `174624.14` (server `174616`) | ret `5251.12` | gen `99220.77` | ver `40028.0`
- **Tokens & Cost:** gen `10211/1372` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `8274/0` (`$0.0` `known_free_tier`) | ledger delta `19857`

**Submitted Prompt:**
```text
Was Kestrelvale permitted to keep buying from Tarnwell Polymers on a single-source basis during 2026? Identify the approval route and the documents that record it.

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Conflicting: approved but lapsed

**[c1] Was Kestrelvale permitted to keep buying from Tarnwell Polymers on a single-source basis during 2026? (conflicting evidence)**
- Internal Audit Report (Internal_Audit_Report_2026.pdf, p. 3) states the Tarnwell Polymers Ltd supply agreement (estimated five-year value £91.2m) was not competitively tendered since 2019 and was awarded as a single-source continuation dated 1 March 2023; it raises a high finding and recommends a refreshed single-source business case presented to the Audit Committee for ratification under clause 5.3 [1]. This indicates single-source continuation occurred but was treated as a control/compliance issue [1].
- Board minutes (Board_Meeting_Minutes_2026.docx, 12 Feb 2026) record a request for procurement exception EX-2026-03 under PRO-PR-004 clause 7 covering continuation of single-source supply from Tarnwell pending execution of the variation deed (and retention of a £250,000 liability cap below the £500,000 floor in clause 6.4) [6]. The Internal Audit exception register (Internal_Audit_Report_2026.pdf, p. 9) records EX-2026-03 (clauses 5.3 and 6.4, single-source continuation and sub-floor liability/cap, Tarnwell) as “Approved by Board; ratified by Audit / Committee 7 May 2026” with expiry “30 Jun 2026 (lapsed / on deed)” [3]. Read together, the sources record an approved exception for part of 2026 but show it lapsed on 30 June 2026; the sources do not state whether a replacement exception or approval covered Tarnwell single-source purchases after 30 June 2026 [3][6].
- FY2025 Annual Report (FY2025_Annual_Report.pdf, p. 9-11) states an external procurement review identified gaps in contract record-keeping and consistency of approval evidence for single-source awards, with remediation expected to complete by Q3 2026 [5]. Q3 2026 Business Review (Q3_2026_Business_Review.pptx, Slide 6) shows Tarnwell spend £17.9m (17.2% of spend) for the nine months, indicating purchases occurred [8]. The FY2026 Annual Report (FY2026_Annual_Report.pdf, p. 3-4) states the revised Tarnwell agreement extended the term to 28 February 2031 and raised the liability cap to £750,000 [13], and the auditor’s report (FY2026_Annual_Report.pdf, p. 13-15) notes the revised agreement introduced tiered rebates [12]; these documents do not state a single-source approval decision for 2026 purchases [12][13].

**[c2] Approval route and documents that record it**
- Policy route (Procurement_and_Compliance_Policy.pdf): clause 4.1 requires competitive tender for contracts with estimated annual value £150,000+ unless an exception is approved under clause 7, and clause 4.6 allows pre-policy contracts to continue until next renewal/extension/material variation [2]. Clause 5.2 requires a single-source business case [2]. Clause 5.3 requires written CFO approval and Audit Committee ratification at its next scheduled meeting for single-source awards with estimated annual value £150,000+ [16].
- Documents recording the request/approval: Board minutes record the EX-2026-03 request under clause 7 for single-source continuation pending execution of the variation deed [6]. The exception register records EX-2026-03 as approved by the Board and ratified by the Audit Committee on 7 May 2026 (expires 30 Jun 2026, lapsed/on deed) [3]. The Internal Audit Report (p. 3) records the recommendation to present a refreshed single-source business case to the Audit Committee for ratification under clause 5.3 [1]. The Internal Audit control test C-02 (p. 6) records the single-source approval control as “CFO approval and Audit Committee ratification,” partially effective (1 exception in 8) [4].
- Record-keeping/evidence documents: FY2025 Annual Report notes gaps in contract record-keeping and consistency of approval evidence for single-source awards [5]. Procurement policy requires tender files, contract records, exception requests and supplier due diligence to be held in the contract management system and retained for seven years (longer where required) [7]. The contract register extract (Internal_Audit_Report_2026.pdf, p. 8) records Tarnwell (KML-TP-2023-01) with review date 18 Jun 2026 as compliant [11]. The variation deed (Supplier_Agreement_Revised_2026.docx, p. 1) is dated 18 June 2026 [14], but its relationship-management/transition section (p. 3-4) does not record the single-source approval route [9].
- Not stated in cited documents: the original agreement (Supplier_Agreement_Original_2023.pdf, p. 3) shows a “Volume rebate” heading only and does not state 2026 single-source approval [10]; the original agreement execution/schedules (p. 7-8) do not state 2026 single-source approval [15].

**Reported source contradictions (reported, not resolved)**
- Opposing polarity (permission/approval): Internal Audit p. 3 treats the Tarnwell single-source continuation as a non-competitively tendered high finding requiring Audit Committee ratification [1], while the exception register p. 9 records EX-2026-03 single-source continuation as approved by the Board and ratified by the Audit Committee on 7 May 2026 (but lapsed 30 Jun 2026) [3].
- Conflicting money figures (different items/measures): Internal Audit p. 3 states an estimated five-year value of £91.2m [1], while Board minutes state a £250,000 liability cap and £500,000 floor [6].
- Conflicting money figures (different items/measures): Internal Audit p. 3 states an estimated five-year value of £91.2m [1], while Q3 2026 Business Review states Tarnwell spend of £17.9m for nine months [8].
```

**Citations:**
- `[1]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[2]` `Procurement_and_Compliance_Policy.pdf` p.2–3 (section: `None`, verified: `partial`): "Page 2 of 8\n4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.\n4."
- `[3]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "The exception register contained four live entries at 30 September 2026.\nThe extract below records the entries relevant to this review.\nEach entry records the clause departed from, the approver and the expiry date.\n| Ref"
- `[4]` `Internal_Audit_Report_2026.pdf` p.6–6 (section: `None`, verified: `verified`): "4.1 The table below summarises the controls tested, the sample size and the conclusion for each.\nA conclusion of \u201cpartially effective\u201d indicates that the control operated in some but not all sampled instances.\nControl te"
- `[5]` `FY2025_Annual_Report.pdf` p.9–11 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The external procurement review identified gaps in contract record-keeping and in the consistency of approval evidence for single-source awards.\nA remediation programme is underway and is expected to complete by the thir"
- `[6]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "4. Procurement exception EX-2026-03. The Head of Procurement presented a request under clause 7 of PRO-PR-004 for an exception covering (a) the continuation of single-source supply from Tarnwell Polymers Ltd pending exec"
- `[7]` `Procurement_and_Compliance_Policy.pdf` p.5–6 (section: `None`, verified: `verified`): "14.1 Tender files, contract records, exception requests and supplier due diligence must be held in the contract management system, not in personal drives or email folders.\nPage 5 of 8\n14.2 Records must be retained for se"
- `[8]` `Q3_2026_Business_Review.pptx` p.6–6 (section: `Slide 6`, verified: `verified`): "## Slide 6\nSupplier spend\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Total supplier spend \u00a3104.2m for the nine months\n\u2022 Tarnwell Polymers: \u00a317.9m, 17.2% of spend\n\u2022 Aalton Steel: \u00a321.4m, 20.5% of spend\n\u2022 Sp"
- `[9]` `Supplier_Agreement_Revised_2026.docx` p.3–4 (section: `12. Relationship management and transition`, verified: `verified`): "## 12. Relationship management and transition\n12.1 Each party shall appoint a relationship manager with authority to resolve operational issues.\nThe Customer's relationship manager is the Head of Procurement, and the Sup"
- `[10]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "8. Volume rebate Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267 Page 3 of 8"
- `[11]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "Twelve of the 42 records in the contract register were tested.\nThe table records the condition found against each record.\n\u201cReview overdue\u201d means that no review was recorded within the 24-month cycle required by clause 9."
- `[12]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[13]` `FY2026_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.\nThis is the fourth consecutive year of dividend growth.\nThe board has also approved a \u00a34.2m investment in a th"
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[15]` `Supplier_Agreement_Original_2023.pdf` p.7–8 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Schedule 6 \u2014 Change control\n1  No change to a Specification, a Product, a manufacturing process or a subcontractor may be implemented without a written change request accepted by the Customer.\n2  A change request shall s"
- `[16]` `Procurement_and_Compliance_Policy.pdf` p.3–3 (section: `None`, verified: `verified`): "5.2 The business case for a single-source award must set out the technical or commercial reason, the alternatives considered, the proposed price benchmark and the duration of the proposed award.\n5.3 Single-source awards "

**Claim Verification:**
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): **[c1] Was Kestrelvale permitted to keep buying from Tarnwell Polymers on a single-source basis during 2026? — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): (conflicting evidence)** — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - Internal Audit Report (Internal_Audit_Report_2026.pdf, p. — _reason: _
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): 3) states the Tarnwell Polymers Ltd supply agreement (estimated five-year value £91.2m) was not competitively tendered since 2019 and was awarded as a single-source continuation dated 1 March 2023; it raises a high finding and recommends a refreshed single-source business case presented to the Audit Committee for ratification under clause 5.3 [1]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): This indicates single-source continuation occurred but was treated as a control/compliance issue [1]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[6]`, comps=`['c1']`): - Board minutes (Board_Meeting_Minutes_2026.docx, 12 Feb 2026) record a request for procurement exception EX-2026-03 under PRO-PR-004 clause 7 covering continuation of single-source supply from Tarnwell pending execution of the variation deed (and retention of a £250,000 liability cap below the £500,000 floor in clause 6.4) [6]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): The Internal Audit exception register (Internal_Audit_Report_2026.pdf, p. — _reason: _
- `error` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): 9) records EX-2026-03 (clauses 5.3 and 6.4, single-source continuation and sub-floor liability/cap, Tarnwell) as “Approved by Board; ratified by Audit / Committee 7 May 2026” with expiry “30 Jun 2026 (lapsed / on deed)” [3]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3, 6]`, comps=`['c1']`): Read together, the sources record an approved exception for part of 2026 but show it lapsed on 30 June 2026; the sources do not state whether a replacement exception or approval covered Tarnwell single-source purchases after 30 June 2026 [3][6]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): - FY2025 Annual Report (FY2025_Annual_Report.pdf, p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1', 'c2']`): 9-11) states an external procurement review identified gaps in contract record-keeping and consistency of approval evidence for single-source awards, with remediation expected to complete by Q3 2026 [5]. — _reason: _
- `error` (verifier=`entailment`, markers=`[8]`, comps=`['c1']`): Q3 2026 Business Review (Q3_2026_Business_Review.pptx, Slide 6) shows Tarnwell spend £17.9m (17.2% of spend) for the nine months, indicating purchases occurred [8]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): The FY2026 Annual Report (FY2026_Annual_Report.pdf, p. — _reason: _
- `error` (verifier=`entailment`, markers=`[13]`, comps=`['c2']`): 3-4) states the revised Tarnwell agreement extended the term to 28 February 2031 and raised the liability cap to £750,000 [13], and the auditor’s report (FY2026_Annual_Report.pdf, p. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[12, 13]`, comps=`['c1', 'c2']`): 13-15) notes the revised agreement introduced tiered rebates [12]; these documents do not state a single-source approval decision for 2026 purchases [12][13]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): **[c2] Approval route and documents that record it** — _reason: _
- `error` (verifier=`entailment`, markers=`[2]`, comps=`['c2']`): - Policy route (Procurement_and_Compliance_Policy.pdf): clause 4.1 requires competitive tender for contracts with estimated annual value £150,000+ unless an exception is approved under clause 7, and clause 4.6 allows pre-policy contracts to continue until next renewal/extension/material variation [2]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[2]`, comps=`['c2']`): Clause 5.2 requires a single-source business case [2]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[16]`, comps=`['c1']`): Clause 5.3 requires written CFO approval and Audit Committee ratification at its next scheduled meeting for single-source awards with estimated annual value £150,000+ [16]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[6]`, comps=`['c1', 'c2']`): - Documents recording the request/approval: Board minutes record the EX-2026-03 request under clause 7 for single-source continuation pending execution of the variation deed [6]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): The exception register records EX-2026-03 as approved by the Board and ratified by the Audit Committee on 7 May 2026 (expires 30 Jun 2026, lapsed/on deed) [3]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): The Internal Audit Report (p. — _reason: _
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): 3) records the recommendation to present a refreshed single-source business case to the Audit Committee for ratification under clause 5.3 [1]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): The Internal Audit control test C-02 (p. — _reason: _
- `error` (verifier=`entailment`, markers=`[4]`, comps=`['c2']`): 6) records the single-source approval control as “CFO approval and Audit Committee ratification,” partially effective (1 exception in 8) [4]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[5]`, comps=`['c2', 'c1']`): - Record-keeping/evidence documents: FY2025 Annual Report notes gaps in contract record-keeping and consistency of approval evidence for single-source awards [5]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7]`, comps=`['c2']`): Procurement policy requires tender files, contract records, exception requests and supplier due diligence to be held in the contract management system and retained for seven years (longer where required) [7]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): The contract register extract (Internal_Audit_Report_2026.pdf, p. — _reason: _
- `error` (verifier=`entailment`, markers=`[11]`, comps=`['c2']`): 8) records Tarnwell (KML-TP-2023-01) with review date 18 Jun 2026 as compliant [11]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): The variation deed (Supplier_Agreement_Revised_2026.docx, p. — _reason: _
- `error` (verifier=`entailment`, markers=`[14]`, comps=`['c1']`): 1) is dated 18 June 2026 [14], but its relationship-management/transition section (p. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[9]`, comps=`['c2']`): 3-4) does not record the single-source approval route [9]. — _reason: _
- `not_answerable` (verifier=`abstention`, markers=`[]`, comps=`[]`): - Not stated in cited documents: the original agreement (Supplier_Agreement_Original_2023.pdf, p. — _reason: explicitly reported missing evidence for component_
- `unsupported` (verifier=`lexical`, markers=`[10]`, comps=`['c1']`): 3) shows a “Volume rebate” heading only and does not state 2026 single-source approval [10]; the original agreement execution/schedules (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[15]`, comps=`['c2']`): 7-8) do not state 2026 single-source approval [15]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): **Reported source contradictions (reported, not resolved)** — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): - Opposing polarity (permission/approval): Internal Audit p. — _reason: _
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): 3 treats the Tarnwell single-source continuation as a non-competitively tendered high finding requiring Audit Committee ratification [1], while the exception register p. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): 9 records EX-2026-03 single-source continuation as approved by the Board and ratified by the Audit Committee on 7 May 2026 (but lapsed 30 Jun 2026) [3]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): - Conflicting money figures (different items/measures): Internal Audit p. — _reason: _
- `error` (verifier=`entailment`, markers=`[1, 6]`, comps=`['c1']`): 3 states an estimated five-year value of £91.2m [1], while Board minutes state a £250,000 liability cap and £500,000 floor [6]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): - Conflicting money figures (different items/measures): Internal Audit p. — _reason: _
- `error` (verifier=`entailment`, markers=`[1, 8]`, comps=`['c1']`): 3 states an estimated five-year value of £91.2m [1], while Q3 2026 Business Review states Tarnwell spend of £17.9m for nine months [8]. — _reason: verification timed out after 20s_

### Q12 (multi_document · hard)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `145899.61` (server `145878`) | ret `2626.0` | gen `79099.4` | ver `35375.0`
- **Tokens & Cost:** gen `14946/1084` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `5288/40` (`$0.0` `known_free_tier`) | ledger delta `26527`

**Submitted Prompt:**
```text
Calculate the service credit, if any, that Tarnwell Polymers owes Kestrelvale for Q3 2026, stating the contractual basis.

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: £67,200 (1.5%)

- **Calculation (Q3 2026, based on cited figures):** Q3 2026 Business Review (Slide 7) reports “On-time delivery 94.2% in Q3 (target 96%, contractual floor 95%)” and “Tarnwell Polymers invoiced £4.48m in the quarter.” [7]. Board minutes (21 Oct 2026) confirm “on-time delivery had improved to 94.2% in the quarter but remained below the 95% service credit threshold, and asked management to quantify the likely credit before the December meeting.” [29]. The original Framework Supply Agreement, Schedule 3, states: “Where on-time delivery in a calendar quarter is below 95 per cent, the Supplier shall credit the Customer with 1.5 per cent of the Charges invoiced in that quarter. Where it is below 90 per cent, the credit is 3.0 per cent.” [30]. At 94.2% (below 95%, not below 90%), the applicable rate is 1.5% [7][29][30]. Calculation: £4.48m × 1.5% = £0.0672m = £67,200 [7][30]. The Q3 review also states “Service credits under Schedule 3 have not yet been quantified,” so the documents do not state a quantified/settled credit amount; £67,200 is calculated from the cited figures [7].

- **Contractual basis / governing version (conflicting timing statements reported):** The service-credit clause is in Schedule 3 of the original Framework Supply Agreement dated 1 March 2023 between Kestrelvale Manufacturing Ltd and Tarnwell Polymers Ltd (KML-TP-2023-01) [20][30]. The 18 June 2026 variation deed relates to that agreement and was executed on 18 June 2026 [14][21][35]. Board minutes (16 July 2026) state the deed was executed on 18 June 2026, revised terms applied from 1 July 2026, and “the price reduction taking effect on 1 August 2026” [25]; Q3 2026 Business Review (Slide 5) states “Variation deed executed 18 June 2026, effective 1 July 2026” and lists revised terms (4.5% price reduction, term to 28 February 2031, £750k liability cap, tiered rebate 1.0%–2.0% above £15.0m, compliance audit right) but does not mention Schedule 3 service credits [12]. The provided variation-deed excerpts do not show Schedule 3 amended; on the available evidence, Schedule 3 of the original agreement governs the Q3 2026 service credit [12][14][20][21][30][35]. Conflict (reported, not resolved): price-reduction effective date is 1 July 2026 in [12] vs 1 August 2026 in [25]; the sources do not provide enough detail to adjust the £4.48m invoiced figure for this conflict [7][12][25].

- **Other relevant documents (no Q3 2026 service-credit amount/rate stated):** Board minutes 18 June 2026 record the variation presentation and tender-threshold context (£150,000) [1][17]; 16 July 2026 also records ERP migration/duplicate vendor accounts [2]; 10 Sept 2026 records an interim dividend of £1,240,000 (different item from the £150,000 threshold in [1]) [3]; 12 Feb 2026 records storm damage [4]. FY2026 Annual Report states the revised Tarnwell agreement strengthens terms and the auditor reviewed the rebate, but does not quantify a Q3 service credit [9][19][31][33]. FY2025 Annual Report provides 2025 delivery/control context but no Q3 2026 service credit [13][18][28]. Financial_Statements_FY2026.xlsx shows Tarnwell FY2026 spend £17,940k and reconciliation to cost of sales but no Q3 service-credit figure [10][26]. Internal Audit reports procurement/control findings, exception register (EX-2026-03), contract register, and PO sample, but no Q3 service-credit calculation [11][23][34][36]. Procurement and Compliance Policy (PRO-PR-004 v4.2) sets procurement controls/definitions/retention but no service-credit rate [5][15][22]. Product Technical Specifications cover KV-440/KV-440X conformity and limitations, not service credits [6][16][24]. Q3 2026 Business Review Slides 4–6 provide segment/supplier-spend context (including Tarnwell £17.9m nine-month spend) but no service-credit amount [27][32]. Original agreement page 3 shows a “Volume rebate” heading only; Schedule 4/5 excerpts cover rebate/reporting, not the Q3 service-credit amount [8][30].
```

**Citations:**
- `[1]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "3. Procurement policy. The Head of Procurement confirmed that the revised policy (version 4.2) had been in force since 1 January 2026 and that the tender threshold was now \u00a3150,000. The board noted that the 2023 agreemen"
- `[2]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 16 July 2026`, verified: `verified`): "3. ERP programme. The Chief Financial Officer reported that the ERP migration had been completed on 14 March 2026 and that 14 duplicate vendor sub-accounts had been identified. Finance had been asked to consolidate them "
- `[3]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 10 September 2026`, verified: `verified`): "3. Dividend. The board approved the payment of an interim dividend of 3.10p per ordinary share, amounting to \u00a31,240,000, payable on 30 September 2026."
- `[4]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "3. Storm damage. The Chief Financial Officer reported that the storm of 18 January had damaged the roof of Bay 3 at Sheffield. Production had resumed after four days. The estimated cost was \u00a30.4m, of which \u00a30.31m was exp"
- `[5]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "3. Definitions"
- `[6]` `Product_Technical_Specifications.pdf` p.2–2 (section: `None`, verified: `verified`): "3. Product family"
- `[7]` `Q3_2026_Business_Review.pptx` p.7–7 (section: `Slide 7`, verified: `verified`): "## Slide 7\nDelivery and quality\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 On-time delivery 94.2% in Q3 (target 96%, contractual floor 95%)\n\u2022 Customer defects 310 PPM in Q3 (target \u2264 250)\n\u2022 Two expedited a"
- `[8]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "8. Volume rebate Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267 Page 3 of 8"
- `[9]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[10]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[11]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "The exception register contained four live entries at 30 September 2026.\nThe extract below records the entries relevant to this review.\nEach entry records the clause departed from, the approver and the expiry date.\n| Ref"
- `[12]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[13]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[15]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[16]` `Product_Technical_Specifications.pdf` p.7–8 (section: `None`, verified: `verified`): "Appendix B \u2014 Declaration of conformity (extract)\nThe declaration supplied with each valve states: the manufacturer (Kestrelvale Manufacturing Ltd, Sheffield); the product description and model; the directive applied (201"
- `[17]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "1. Variation of the Tarnwell Polymers agreement. The Chief Financial Officer presented the negotiated terms of a variation deed with Tarnwell Polymers Ltd. The principal terms were:"
- `[18]` `FY2025_Annual_Report.pdf` p.9–11 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The external procurement review identified gaps in contract record-keeping and in the consistency of approval evidence for single-source awards.\nA remediation programme is underway and is expected to complete by the thir"
- `[19]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[20]` `Supplier_Agreement_Original_2023.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nFramework Supply Agreement Dated 1 March 2023\n| Reference | Framework Supply Agreement \u2014 Tarnwell Polymers Ltd |\n| --- | --- |\n| Supplier | Tarnwell Polymers Ltd |\n| Supplier number | SUP-00"
- `[21]` `Supplier_Agreement_Revised_2026.docx` p.6–6 (section: `Execution`, verified: `verified`): "## Execution\nExecuted as a deed on 18 June 2026.\nSigned for and on behalf of KESTRELVALE MANUFACTURING LTD\nName: Rebecca Thorne\nPosition: Chief Financial Officer\nSigned for and on behalf of TARNWELL POLYMERS LTD\nName: Ia"
- `[22]` `Procurement_and_Compliance_Policy.pdf` p.7–8 (section: `None`, verified: `verified`): "Where this summary differs from the operative clause, the operative clause prevails.\nAppendix D \u2014 Delegation of authority\nThe following limits apply to the approval of expenditure and contracts.\nA person may not approve "
- `[23]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "| PO number | Supplier | Value (\u00a3) | PO date | Invoice date | Exception |\n| --- | --- | --- | --- | --- | --- |\n| PO-2026-0408 | Tarnwell Polymers Ltd | 184,200 | 12 May 2026 | 18 May 2026 | None |\n| PO-2026-0412 | Tarnw"
- `[24]` `Product_Technical_Specifications.pdf` p.4–4 (section: `None`, verified: `verified`): "11. Limitations and prohibited service"
- `[25]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 16 July 2026`, verified: `verified`): "1. Minutes of 18 June 2026 were approved. The Chief Financial Officer confirmed that the variation deed with Tarnwell Polymers Ltd had been executed on 18 June 2026 and that the revised terms applied from 1 July 2026, wi"
- `[26]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Index`, verified: `verified`): "## Sheet: Index\n| Kestrelvale Manufacturing Ltd |  |\n| --- | --- |\n| Consolidated financial statements \u2014 working file |  |\n| Year ended 31 December 2026 |  |\n| Prepared by | Jonathan Peel, Group Financial Controller |\n| "
- `[27]` `Q3_2026_Business_Review.pptx` p.4–4 (section: `Slide 4`, verified: `verified`): "## Slide 4\nSegment performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Fluid Handling: \u00a355.6m, +4.9%, margin held by surcharge recovery\n\u2022 Precision Seals: \u00a330.4m, +2.8%, KV-440X launch costs absorbed\n\u2022 "
- `[28]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[29]` `Board_Meeting_Minutes_2026.docx` p.4–4 (section: `Meeting held 21 October 2026`, verified: `verified`): "1. Q3 trading. The Chief Executive presented the results for the nine months to September. Revenue was \u00a3116.9m against \u00a3111.2m in the prior year. Gross margin had fallen to 34.1% and operating profit to \u00a39.8m. The board "
- `[30]` `Supplier_Agreement_Original_2023.pdf` p.6–7 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "The quality target is not more than 250 defective parts per million.\n3  The Supplier shall submit a corrective action plan within ten Business Days of a written request following any month in which either target is misse"
- `[31]` `FY2026_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Tarnwell Polymers Ltd supplied 17.4% of the group's cost of sales in 2026.\nThe revised agreement to 2031 reduces contractual uncertainty but does not remove operational dependence.\nDual-tooling now covers 61% of critical"
- `[32]` `Q3_2026_Business_Review.pptx` p.6–6 (section: `Slide 6`, verified: `verified`): "## Slide 6\nSupplier spend\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Total supplier spend \u00a3104.2m for the nine months\n\u2022 Tarnwell Polymers: \u00a317.9m, 17.2% of spend\n\u2022 Aalton Steel: \u00a321.4m, 20.5% of spend\n\u2022 Sp"
- `[33]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[34]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "Twelve of the 42 records in the contract register were tested.\nThe table records the condition found against each record.\n\u201cReview overdue\u201d means that no review was recorded within the 24-month cycle required by clause 9."
- `[35]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `Parties`, verified: `verified`): "## Parties\n(1) KESTRELVALE MANUFACTURING LTD, a company incorporated in England and Wales (company number 08841267) whose registered office is at Unit 7, Brightside Industrial Estate, Sheffield S9 2LR (the \u201cCustomer\u201d); a"
- `[36]` `Internal_Audit_Report_2026.pdf` p.4–4 (section: `None`, verified: `verified`): "Criteria.\nClause 8.2 of PRO-PR-004 requires a purchase order to be raised before the supplier's invoice is received, and prohibits payment where there is no matching purchase order.\nCause.\nTwo of the three orders related"

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): - **Calculation (Q3 2026, based on cited figures):** Q3 2026 Business Review (Slide 7) reports “On-time delivery 94.2% in Q3 (target 96%, contractual floor 95%)” and “Tarnwell Polymers invoiced £4.48m in the quarter.” [7]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[29]`, comps=`['c1']`): Board minutes (21 Oct 2026) confirm “on-time delivery had improved to 94.2% in the quarter but remained below the 95% service credit threshold, and asked management to quantify the likely credit before the December meeting.” [29]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): The original Framework Supply Agreement, Schedule 3, states: “Where on-time delivery in a calendar quarter is below 95 per cent, the Supplier shall credit the Customer with 1.5 per cent of the Charges invoiced in that quarter. — _reason: _
- `error` (verifier=`entailment`, markers=`[30]`, comps=`['c1']`): Where it is below 90 per cent, the credit is 3.0 per cent.” [30]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7, 29, 30]`, comps=`['c1']`): At 94.2% (below 95%, not below 90%), the applicable rate is 1.5% [7][29][30]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[7, 30]`, comps=`['c1']`): Calculation: £4.48m × 1.5% = £0.0672m = £67,200 [7][30]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[7]`, comps=`['c1']`): The Q3 review also states “Service credits under Schedule 3 have not yet been quantified,” so the documents do not state a quantified/settled credit amount; £67,200 is calculated from the cited figures [7]. — _reason: _
- `error` (verifier=`entailment`, markers=`[20, 30]`, comps=`['c1']`): - **Contractual basis / governing version (conflicting timing statements reported):** The service-credit clause is in Schedule 3 of the original Framework Supply Agreement dated 1 March 2023 between Kestrelvale Manufacturing Ltd and Tarnwell Polymers Ltd (KML-TP-2023-01) [20][30]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[14, 21, 35]`, comps=`['c1']`): The 18 June 2026 variation deed relates to that agreement and was executed on 18 June 2026 [14][21][35]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[25, 12]`, comps=`['c1']`): Board minutes (16 July 2026) state the deed was executed on 18 June 2026, revised terms applied from 1 July 2026, and “the price reduction taking effect on 1 August 2026” [25]; Q3 2026 Business Review (Slide 5) states “Variation deed executed 18 June 2026, effective 1 July 2026” and lists revised terms (4.5% price reduction, term to 28 February 2031, £750k liability cap, tiered rebate 1.0%–2.0% above £15.0m, compliance audit right) but does not mention Schedule 3 service credits [12]. — _reason: _
- `error` (verifier=`entailment`, markers=`[12, 14, 20, 21, 30, 35]`, comps=`['c1']`): The provided variation-deed excerpts do not show Schedule 3 amended; on the available evidence, Schedule 3 of the original agreement governs the Q3 2026 service credit [12][14][20][21][30][35]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[12, 25, 7]`, comps=`['c1']`): Conflict (reported, not resolved): price-reduction effective date is 1 July 2026 in [12] vs 1 August 2026 in [25]; the sources do not provide enough detail to adjust the £4.48m invoiced figure for this conflict [7][12][25]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[1, 17, 2, 3, 4]`, comps=`['c1']`): - **Other relevant documents (no Q3 2026 service-credit amount/rate stated):** Board minutes 18 June 2026 record the variation presentation and tender-threshold context (£150,000) [1][17]; 16 July 2026 also records ERP migration/duplicate vendor accounts [2]; 10 Sept 2026 records an interim dividend of £1,240,000 (different item from the £150,000 threshold in [1]) [3]; 12 Feb 2026 records storm damage [4]. — _reason: _
- `error` (verifier=`entailment`, markers=`[9, 19, 31, 33]`, comps=`['c1']`): FY2026 Annual Report states the revised Tarnwell agreement strengthens terms and the auditor reviewed the rebate, but does not quantify a Q3 service credit [9][19][31][33]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[13, 18, 28]`, comps=`['c1']`): FY2025 Annual Report provides 2025 delivery/control context but no Q3 2026 service credit [13][18][28]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[10, 26]`, comps=`['c1']`): Financial_Statements_FY2026.xlsx shows Tarnwell FY2026 spend £17,940k and reconciliation to cost of sales but no Q3 service-credit figure [10][26]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[11, 23, 34, 36]`, comps=`['c1']`): Internal Audit reports procurement/control findings, exception register (EX-2026-03), contract register, and PO sample, but no Q3 service-credit calculation [11][23][34][36]. — _reason: _
- `error` (verifier=`entailment`, markers=`[5, 15, 22]`, comps=`['c1']`): Procurement and Compliance Policy (PRO-PR-004 v4.2) sets procurement controls/definitions/retention but no service-credit rate [5][15][22]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[6, 16, 24]`, comps=`['c1']`): Product Technical Specifications cover KV-440/KV-440X conformity and limitations, not service credits [6][16][24]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[27, 32]`, comps=`['c1']`): Q3 2026 Business Review Slides 4–6 provide segment/supplier-spend context (including Tarnwell £17.9m nine-month spend) but no service-credit amount [27][32]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`entailment`, markers=`[8, 30]`, comps=`['c1']`): Original agreement page 3 shows a “Volume rebate” heading only; Schedule 4/5 excerpts cover rebate/reporting, not the Q3 service-credit amount [8][30]. — _reason: Evidence shows page 3 includes service credits and Schedule 4, not heading only._

### Q13 (multi_document · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `133056.74` (server `133022`) | ret `2478.68` | gen `89763.25` | ver `23100.0`
- **Tokens & Cost:** gen `10994/893` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `5540/380` (`$0.0` `known_free_tier`) | ledger delta `23795`

**Submitted Prompt:**
```text
Does the liability cap in the 2026 variation deed satisfy the group's own procurement policy for critical components? Explain with reference to the relevant clause and figure.

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Liability cap not stated

**[c1] Whether the 2026 variation deed cap satisfies the policy (critical components):** The provided sources do not state the liability cap figure in the 18 June 2026 variation deed between Kestrelvale Manufacturing Ltd and Tarnwell Polymers Ltd, so they do not establish whether that cap satisfies the group’s Procurement and Compliance Policy for critical components [4] [6]. The Internal Audit exception register records EX-2026-03 (clauses 5.3 and 6.4, “Single-source continuation and sub-floor liability / cap, Tarnwell Polymers Ltd”) as “Approved by Board; ratified by Audit / Committee 7 May 2026” and “Expires 30 Jun 2026 (lapsed / on deed)”; this shows a sub-floor cap exception was approved but lapsed on the deed, and it does not state the deed’s cap figure [4]. The revised agreement excerpt adds a compliance audit right (clause 14.5) but does not state a liability cap [6].

The applicable policy is PRO-PR-004 v4.2 (effective 1 January 2026; supersedes v3.1) [5]. Its purpose includes managing supplier risk and legal/regulatory obligations [8], and section 6 sets contract terms [1]. Clause 6.4 applies where a contract relates to a critical component and the supplier’s liability cap is below £500,000: the contract must be approved by the Head of Procurement and by Legal before signature, and the approval must record why a lower cap is acceptable and what other protection (insurance, tooling ownership, escrow) is in place [7]. Appendix A designates polymer seals (e.g., PS-220, PS-310) and valve bodies (e.g., KV-440, KV-440X) as critical components [3]. The original agreement excerpts do not state a liability cap figure [2] [9].

**[c2] Relevant clause and figure (and conflicts):** The relevant figure is £500,000 for critical components [3] [7].
- Operative clause (Procurement Policy, p. 4): clause 6.4 requires Head of Procurement and Legal approval before signature where a critical-component contract’s supplier liability cap is below £500,000, with recorded justification and other protection [7].
- Appendix C summary (Procurement Policy, p. 7): “6.4 liability cap floor | No floor | £500,000 for critical components” [3]. Appendix C also states: “Where this summary differs from the operative clause, the operative clause prevails” [3]. Conflict reported (p. 7 vs p. 4): the summary presents a £500,000 floor for critical components [3], while the operative clause permits a cap below £500,000 with required approvals/recorded protections [7]; the operative clause prevails where they differ [3].
- Conflict reported (Policy p. 7 vs Internal Audit p. 9): the policy sets the £500,000 critical-component liability-cap control/floor [3] [7], while the audit register records EX-2026-03 as an approved sub-floor liability/cap for Tarnwell Polymers Ltd (clauses 5.3 and 6.4), ratified by the Audit Committee on 7 May 2026 but expired 30 June 2026 (lapsed/on deed) [4]. The sources do not state the deed’s cap amount or whether post-lapse approval/protections were recorded [4] [6].

**Other relevant sources (no deed cap figure stated):** Procurement Policy delegation/retention/tender criteria do not state the deed cap (Appendix D/E/F) [10]; contract review requires review at least every 24 months [12]; policy changes to a threshold apply only to commitments made after the effective date (commitments already made governed by the policy in force when made, subject to clause 4.6) [14]. FY2025 and FY2026 Annual Report excerpts do not state the deed liability cap [11] [13]. Product Technical Specifications (KV-440/KV-440X, Rev C) do not state the deed liability cap [15].
```

**Citations:**
- `[1]` `Procurement_and_Compliance_Policy.pdf` p.3–3 (section: `None`, verified: `verified`): "6. Contract terms Procurement and Compliance Policy Kestrelvale Manufacturing Ltd \u00b7 08841267 Page 3 of 8"
- `[2]` `Supplier_Agreement_Original_2023.pdf` p.2–2 (section: `None`, verified: `verified`): "1. Definitions and interpretation 1.1  In this Agreement: \u201cAffiliate\u201d means any entity controlling, controlled by or under common control with a party; \u201cBusiness Day\u201d means a day other than a Saturday, Sunday or public h"
- `[3]` `Procurement_and_Compliance_Policy.pdf` p.7–7 (section: `None`, verified: `verified`): "Procurement and Compliance Policy Kestrelvale Manufacturing Ltd \u00b7 08841267\nAppendix A \u2014 Critical components\nThe following categories are designated critical components for the purposes of clause 6.4.\nThe list is maintain"
- `[4]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "The exception register contained four live entries at 30 September 2026.\nThe extract below records the entries relevant to this review.\nEach entry records the clause departed from, the approver and the expiry date.\n| Ref"
- `[5]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[6]` `Supplier_Agreement_Revised_2026.docx` p.3–3 (section: `8. Compliance audit rights`, verified: `verified`): "## 8. Compliance audit rights\n8.1 A new clause 14.5 shall be inserted as follows:\n\u201c14.5 The Supplier shall permit the Customer, on not less than 30 days' written notice and not more than once in any twelve-month period, "
- `[7]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "6.1 All contracts must be in writing and must include the group's standard terms on payment, termination, audit, anti-bribery, confidentiality, data protection and governing law, or an approved deviation recorded under c"
- `[8]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "1.1 This policy sets out the minimum standards that apply to the purchase of goods and services by Kestrelvale Manufacturing Ltd and its subsidiaries.\nIt exists to ensure that the group obtains value for money, manages s"
- `[9]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "7. Quality, warranties and remedies 7.1  The Supplier warrants that each Product shall conform to the Specification, be free from defects in design, material and workmanship, and comply with all applicable law, including"
- `[10]` `Procurement_and_Compliance_Policy.pdf` p.7–8 (section: `None`, verified: `verified`): "Where this summary differs from the operative clause, the operative clause prevails.\nAppendix D \u2014 Delegation of authority\nThe following limits apply to the approval of expenditure and contracts.\nA person may not approve "
- `[11]` `FY2025_Annual_Report.pdf` p.12–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 12 of 20\nStatement of directors' responsibilities\nThe directors are responsible for preparing the Annual Report and the financial statements i"
- `[12]` `Procurement_and_Compliance_Policy.pdf` p.5–5 (section: `None`, verified: `verified`): "Procurement and Compliance Policy Kestrelvale Manufacturing Ltd \u00b7 08841267\n9.1 Every contract must be reviewed at least once every 24 months to confirm that it remains compliant with this policy, that the commercial term"
- `[13]` `FY2026_Annual_Report.pdf` p.11–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nDividends\nAn interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (\u00a31,240,000).\nThe directors"
- `[14]` `Procurement_and_Compliance_Policy.pdf` p.6–6 (section: `None`, verified: `verified`): "15. Review 15.1 This policy is reviewed at least every 24 months, or earlier if there is a material change in law, organisational structure or risk appetite. 15.2 Proposed changes must be consulted on with the Audit Comm"
- `[15]` `Product_Technical_Specifications.pdf` p.1–1 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nTechnical Specification KV-440 / KV-440X \u00b7 Document TS-440 \u00b7 Rev C \u00b7 12 September 2026\nReference KV-440 and KV-440X Valve Series \u2014 Technical Specification\nApplies to KV-440 and KV-440X valve"

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[4, 6]`, comps=`['c1']`): **[c1] Whether the 2026 variation deed cap satisfies the policy (critical components):** The provided sources do not state the liability cap figure in the 18 June 2026 variation deed between Kestrelvale Manufacturing Ltd and Tarnwell Polymers Ltd, so they do not establish whether that cap satisfies the group’s Procurement and Compliance Policy for critical components [4] [6]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): The Internal Audit exception register records EX-2026-03 (clauses 5.3 and 6.4, “Single-source continuation and sub-floor liability / cap, Tarnwell Polymers Ltd”) as “Approved by Board; ratified by Audit / Committee 7 May 2026” and “Expires 30 Jun 2026 (lapsed / on deed)”; this shows a sub-floor cap exception was approved but lapsed on the deed, and it does not state the deed’s cap figure [4]. — _reason: Register row matches all stated details; no cap figure given._
- `supported` (verifier=`entailment`, markers=`[6]`, comps=`['c2', 'c1']`): The revised agreement excerpt adds a compliance audit right (clause 14.5) but does not state a liability cap [6]. — _reason: Clause 14.5 adds audit right; no liability cap stated._
- `supported` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): The applicable policy is PRO-PR-004 v4.2 (effective 1 January 2026; supersedes v3.1) [5]. — _reason: Policy reference, effective date, and superseded version match._
- `supported` (verifier=`entailment`, markers=`[8, 1]`, comps=`['c1']`): Its purpose includes managing supplier risk and legal/regulatory obligations [8], and section 6 sets contract terms [1]. — _reason: Purpose and section 6 contract terms are stated._
- `supported` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): Clause 6.4 applies where a contract relates to a critical component and the supplier’s liability cap is below £500,000: the contract must be approved by the Head of Procurement and by Legal before signature, and the approval must record why a lower cap is acceptable and what other protection (insurance, tooling ownership, escrow) is in place [7]. — _reason: Clause 6.4 conditions and approval requirements match exactly._
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): Appendix A designates polymer seals (e.g., PS-220, PS-310) and valve bodies (e.g., KV-440, KV-440X) as critical components [3]. — _reason: Appendix A lists both categories and examples as critical._
- `supported` (verifier=`entailment`, markers=`[2, 9]`, comps=`['c2']`): The original agreement excerpts do not state a liability cap figure [2] [9]. — _reason: Provided agreement excerpts contain no liability cap figure._
- `supported` (verifier=`entailment`, markers=`[3, 7]`, comps=`['c2']`): **[c2] Relevant clause and figure (and conflicts):** The relevant figure is £500,000 for critical components [3] [7]. — _reason: Both sources state £500,000 floor for critical components._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - Operative clause (Procurement Policy, p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[7]`, comps=`['c1']`): 4): clause 6.4 requires Head of Procurement and Legal approval before signature where a critical-component contract’s supplier liability cap is below £500,000, with recorded justification and other protection [7]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - Appendix C summary (Procurement Policy, p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): 7): “6.4 liability cap floor | No floor | £500,000 for critical components” [3]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c2']`): Appendix C also states: “Where this summary differs from the operative clause, the operative clause prevails” [3]. — _reason: Appendix C contains the quoted precedence statement._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): Conflict reported (p. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): 7 vs p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[3, 7]`, comps=`['c1']`): 4): the summary presents a £500,000 floor for critical components [3], while the operative clause permits a cap below £500,000 with required approvals/recorded protections [7]; the operative clause prevails where they differ [3]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - Conflict reported (Policy p. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): 7 vs Internal Audit p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[3, 7, 4]`, comps=`['c1']`): 9): the policy sets the £500,000 critical-component liability-cap control/floor [3] [7], while the audit register records EX-2026-03 as an approved sub-floor liability/cap for Tarnwell Polymers Ltd (clauses 5.3 and 6.4), ratified by the Audit Committee on 7 May 2026 but expired 30 June 2026 (lapsed/on deed) [4]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[4, 6]`, comps=`['c2']`): The sources do not state the deed’s cap amount or whether post-lapse approval/protections were recorded [4] [6]. — _reason: Neither source states deed cap amount or post-lapse approvals._
- `supported` (verifier=`entailment`, markers=`[10, 12, 14]`, comps=`['c1']`): **Other relevant sources (no deed cap figure stated):** Procurement Policy delegation/retention/tender criteria do not state the deed cap (Appendix D/E/F) [10]; contract review requires review at least every 24 months [12]; policy changes to a threshold apply only to commitments made after the effective date (commitments already made governed by the policy in force when made, subject to clause 4.6) [14]. — _reason: All cited policy provisions match; no deed cap stated._
- `supported` (verifier=`entailment`, markers=`[11, 13]`, comps=`['c2', 'c1']`): FY2025 and FY2026 Annual Report excerpts do not state the deed liability cap [11] [13]. — _reason: Annual report excerpts do not mention deed liability cap._
- `supported` (verifier=`entailment`, markers=`[15]`, comps=`['c1']`): Product Technical Specifications (KV-440/KV-440X, Rev C) do not state the deed liability cap [15]. — _reason: Specification text contains no deed liability cap._

### Q14 (multi_document · hard)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `140292.91` (server `140254`) | ret `3499.99` | gen `86671.53` | ver `20008.0`
- **Tokens & Cost:** gen `8953/694` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `4465/0` (`$0.0` `known_free_tier`) | ledger delta `14112`

**Submitted Prompt:**
```text
The internal audit report says the supplier rebate had not been accrued, while the annual report recognises a rebate. Are these statements contradictory? Explain.

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not contradictory; different timings

- [c1] Not contradictory on the available evidence; the assigned sources do not contain the two rebate statements [1][3][5][7][9]. [1] shows FY2025 cash flow/position only (“Net cash from operating activities 17,640 15,180”) and no rebate accrual/recognition [1]. [3] contains anti-bribery/modern-slavery obligations, not rebate accounting [3]. [5] states the original rebate: “Where the aggregate Charges invoiced in a Contract Year exceed £12,000,000, the Supplier shall pay to the Customer a rebate equal to 0.5 per cent of the Charges invoiced in that Contract Year.” but does not state accrual/recognition [5]. [7] states the FY2026 workbook “supports the audited financial statements but is not itself audited” and gives no rebate accrual [7]. [9] records “the timetable for approval of the 2026 financial statements in March 2027” and no rebate accrual/recognition [9].

- [c2] Explanation (different timing/record): Internal Audit reported that at 30 September 2026 “no rebate had been accrued in the management accounts” (expected £179,400; nine-month overstatement £134,550) and management responded that a monthly accrual started from the November 2026 close and “The full-year rebate of £179,400 has been recognised in the draft 2026 financial statements.” [16]. The FY2026 auditor’s report states “The group recognised £179,400 in cost of sales for the year.” [13]. These are not contradictory because the “not accrued” statement refers to management accounts at 30 September 2026, while recognition refers to the draft/year-end 2026 financial statements [13][16][9]. The assigned sources do not explain this: [2] concerns furnace capacity [2]; [4] is product limitations/prohibited service [4]; [6] is a data-processing clause [6]; [8] shows the FY2026 cash flow summary with no rebate line [8]; [10] is only a “Post balance sheet events” heading [10].

- Other relevant sources (no rebate accrual/recognition statement): [11] requires suppliers with annual spend above £100,000 to provide a modern slavery statement or written confirmation that they are not required to publish one [11]; [12] reports prior-audit finding follow-up, not the rebate [12]; [14] covers relationship management/transition obligations [14]; [15] requires audit findings to be recorded in a written report within 20 Business Days [15].

- Reported source conflicts (not resolved): [3][6] state the supplier shall publish an annual slavery/trafficking statement where required by section 54 of the Modern Slavery Act 2015 and confirm status in writing on request [3][6], while [11] requires a modern slavery statement or written confirmation for suppliers with annual spend above £100,000 [11]. [5] states a 0.5% rebate above £12,000,000 in a Contract Year [5], while [11] states compliance-screening requirements and no rebate term [5][11]; the sources do not reconcile these different provisions [5][11].
```

**Citations:**
- `[1]` `FY2025_Annual_Report.pdf` p.17–19 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Retained earnings 42,870 36,390\nTotal equity 46,870 40,390\nThe financial statements were approved by the board on 12 March 2026 and signed on its behalf by Rebecca Thorne, Chief Financial Officer.\nAnnual Report and Accou"
- `[2]` `Board_Meeting_Minutes_2026.docx` p.4–4 (section: `Meeting held 21 October 2026`, verified: `verified`): "3. Capacity. The board considered the case for a third annealing furnace at Sheffield. The Chief Executive explained that the existing furnaces constrained valve-body output at approximately 81% utilisation. The board as"
- `[3]` `Supplier_Agreement_Original_2023.pdf` p.5–5 (section: `None`, verified: `verified`): "14. Anti-bribery, modern slavery and compliance 14.1  The Supplier shall comply with the Bribery Act 2010 and shall not offer or accept any financial or other advantage in connection with this Agreement. 14.2  The Suppli"
- `[4]` `Product_Technical_Specifications.pdf` p.4–4 (section: `None`, verified: `verified`): "11. Limitations and prohibited service"
- `[5]` `Supplier_Agreement_Original_2023.pdf` p.4–4 (section: `None`, verified: `verified`): "8.1  The Supplier shall maintain records of the Charges invoiced in each Contract Year and shall provide a statement of those Charges within 30 days of the end of each Contract Year.\n8.2  Where the aggregate Charges invo"
- `[6]` `Supplier_Agreement_Original_2023.pdf` p.5–5 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "16. Data protection 16.1  Where the Supplier processes personal data on behalf of the Customer it shall do so only on documented instructions and in accordance with the UK GDPR."
- `[7]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Index`, verified: `verified`): "## Sheet: Index\n| Kestrelvale Manufacturing Ltd |  |\n| --- | --- |\n| Consolidated financial statements \u2014 working file |  |\n| Year ended 31 December 2026 |  |\n| Prepared by | Jonathan Peel, Group Financial Controller |\n| "
- `[8]` `Financial_Statements_FY2026.xlsx` p.2–2 (section: `Sheet: Cash Flow`, verified: `verified`): "## Sheet: Cash Flow\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated cash flow statement (summary) |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  | "
- `[9]` `Board_Meeting_Minutes_2026.docx` p.4–4 (section: `Meeting held 3 December 2026`, verified: `verified`): "5. Annual report. The board noted the timetable for approval of the 2026 financial statements in March 2027."
- `[10]` `FY2025_Annual_Report.pdf` p.20–20 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "12. Post balance sheet events"
- `[11]` `Procurement_and_Compliance_Policy.pdf` p.5–5 (section: `None`, verified: `verified`): "11.1 Suppliers with an annual spend above \u00a3100,000 must provide a modern slavery statement or written confirmation that they are not required to publish one.\n11.2 All suppliers must be screened against sanctions lists be"
- `[12]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "| Prior ref | Finding | Reported status | Audit conclusion |\n| --- | --- | --- | --- |\n| IA-2024-07 | Stock count variance above tolerance | Closed 2025 | Reopened \u2014 recurred (F-08) |\n| IA-2025-02 | Contract register inc"
- `[13]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.3–4 (section: `12. Relationship management and transition`, verified: `verified`): "## 12. Relationship management and transition\n12.1 Each party shall appoint a relationship manager with authority to resolve operational issues.\nThe Customer's relationship manager is the Head of Procurement, and the Sup"
- `[15]` `Supplier_Agreement_Revised_2026.docx` p.4–4 (section: `Annex 1 — Compliance audit protocol`, verified: `verified`): "4. Findings shall be recorded in a written report within 20 Business Days of the closing meeting."
- `[16]` `Internal_Audit_Report_2026.pdf` p.3–4 (section: `None`, verified: `verified`): "Owner: Tomasz Wieczorek.\nDue: 30 April 2027.\nF-02 \u2014 FY2026 rebate not accrued (Medium) Condition.\nUnder the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced va"

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[1, 3, 5, 7, 9]`, comps=`['c1']`): - [c1] Not contradictory on the available evidence; the assigned sources do not contain the two rebate statements [1][3][5][7][9]. [1] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1, 3]`, comps=`['c1']`): shows FY2025 cash flow/position only (“Net cash from operating activities 17,640 15,180”) and no rebate accrual/recognition [1]. [3] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3, 5]`, comps=`['c1']`): contains anti-bribery/modern-slavery obligations, not rebate accounting [3]. [5] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[5, 7]`, comps=`['c1']`): states the original rebate: “Where the aggregate Charges invoiced in a Contract Year exceed £12,000,000, the Supplier shall pay to the Customer a rebate equal to 0.5 per cent of the Charges invoiced in that Contract Year.” but does not state accrual/recognition [5]. [7] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7, 9]`, comps=`['c1']`): states the FY2026 workbook “supports the audited financial statements but is not itself audited” and gives no rebate accrual [7]. [9] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[9]`, comps=`['c1']`): records “the timetable for approval of the 2026 financial statements in March 2027” and no rebate accrual/recognition [9]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[16]`, comps=`['c2']`): - [c2] Explanation (different timing/record): Internal Audit reported that at 30 September 2026 “no rebate had been accrued in the management accounts” (expected £179,400; nine-month overstatement £134,550) and management responded that a monthly accrual started from the November 2026 close and “The full-year rebate of £179,400 has been recognised in the draft 2026 financial statements.” [16]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[13]`, comps=`['c1']`): The FY2026 auditor’s report states “The group recognised £179,400 in cost of sales for the year.” [13]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[13, 16, 9]`, comps=`['c1']`): These are not contradictory because the “not accrued” statement refers to management accounts at 30 September 2026, while recognition refers to the draft/year-end 2026 financial statements [13][16][9]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[2, 4, 6, 8, 10]`, comps=`['c2']`): The assigned sources do not explain this: [2] concerns furnace capacity [2]; [4] is product limitations/prohibited service [4]; [6] is a data-processing clause [6]; [8] shows the FY2026 cash flow summary with no rebate line [8]; [10] is only a “Post balance sheet events” heading [10]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[11, 12, 14, 15]`, comps=`['c1']`): - Other relevant sources (no rebate accrual/recognition statement): [11] requires suppliers with annual spend above £100,000 to provide a modern slavery statement or written confirmation that they are not required to publish one [11]; [12] reports prior-audit finding follow-up, not the rebate [12]; [14] covers relationship management/transition obligations [14]; [15] requires audit findings to be recorded in a written report within 20 Business Days [15]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[3, 6, 11, 5]`, comps=`['c1']`): - Reported source conflicts (not resolved): [3][6] state the supplier shall publish an annual slavery/trafficking statement where required by section 54 of the Modern Slavery Act 2015 and confirm status in writing on request [3][6], while [11] requires a modern slavery statement or written confirmation for suppliers with annual spend above £100,000 [11]. [5] — _reason: _
- `error` (verifier=`entailment`, markers=`[5, 11]`, comps=`['c1']`): states a 0.5% rebate above £12,000,000 in a Contract Year [5], while [11] states compliance-screening requirements and no rebate term [5][11]; the sources do not reconcile these different provisions [5][11]. — _reason: verification timed out after 20s_

### Q15 (multi_document · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `113023.44` (server `113000`) | ret `5722.66` | gen `69227.61` | ver `12161.0`
- **Tokens & Cost:** gen `9801/733` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `3177/305` (`$0.0` `known_free_tier`) | ledger delta `18685`

**Submitted Prompt:**
```text
Does the supplier spend workbook reconcile to the income statement, and which supplier accounted for the largest share of FY2026 spend?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Reconciles; Aalton Steel largest

**[c1] Does the supplier spend workbook reconcile to the income statement?**
- Yes, the workbook states “Supplier spend is stated on an invoiced basis and reconciles to cost of sales.” [1]
- The Supplier Spend sheet lists FY2026 spend as £17,940k (Tarnwell Polymers Ltd), £21,360k (Aalton Steel Group), £9,480k (Brightwell Logistics Ltd), £6,220k (Kensington Elastomers Ltd), and £47,880k (All other suppliers, aggregated), totaling £102,880k (£17,940k+£21,360k+£9,480k+£6,220k+£47,880k=£102,880k), and states “Formula: sum of supplier spend; reconciles to cost of sales.” [2]
- The income statement shows FY2026 cost of sales of -£102,880k, which matches the supplier spend total [11]
- The Q3 2026 review reports total supplier spend of £104.2m for the nine months (a different period) and does not state whether the FY2026 workbook reconciles to the income statement [3]
- The FY2026 annual report reports FY2026 results but does not state supplier spend workbook reconciliation to the income statement [5]
- The internal audit report states spend analytics were reconciled to the general ledger for three months with no differences above £1,000, but it does not state that the FY2026 supplier spend workbook reconciles to the income statement [7]
- The board minutes extracts do not state supplier spend workbook reconciliation to the income statement [9]

**[c2] Which supplier accounted for the largest share of FY2026 spend?**
- Among named suppliers, Aalton Steel Group accounted for the largest share of FY2026 spend: £21,360k of £102,880k (20.8%) [2]
- For comparison, Tarnwell Polymers Ltd was £17,940k (17.4%), Brightwell Logistics Ltd £9,480k (9.2%), Kensington Elastomers Ltd £6,220k (6.0%), and All other suppliers (aggregated) was £47,880k (46.5%); “All other suppliers (aggregated)” is larger than any single named supplier but is an aggregated category, not a single supplier [2]
- The FY2025 annual report excerpt does not state FY2026 supplier spend shares [4]
- The internal audit report excerpt does not state FY2026 supplier spend shares [6]
- The FY2026 annual report directors’ report excerpt does not state FY2026 supplier spend shares [8]
- The segment analysis sheet shows segment revenue and operating profit, not FY2026 supplier spend shares [10]

**Other sources (not answering c1 or c2):** The procurement policy section heading does not provide evidence on workbook reconciliation or FY2026 supplier spend shares [12]. The FY2025 annual report front matter does not provide evidence on workbook reconciliation or FY2026 supplier spend shares [13]. The 2023 supplier agreement does not provide evidence on workbook reconciliation or FY2026 supplier spend shares [14]. The 2026 variation deed execution block does not provide evidence on workbook reconciliation or FY2026 supplier spend shares [15]. The product technical specifications do not provide evidence on workbook reconciliation or FY2026 supplier spend shares [16].
```

**Citations:**
- `[1]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Index`, verified: `verified`): "## Sheet: Index\n| Kestrelvale Manufacturing Ltd |  |\n| --- | --- |\n| Consolidated financial statements \u2014 working file |  |\n| Year ended 31 December 2026 |  |\n| Prepared by | Jonathan Peel, Group Financial Controller |\n| "
- `[2]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[3]` `Q3_2026_Business_Review.pptx` p.6–6 (section: `Slide 6`, verified: `verified`): "## Slide 6\nSupplier spend\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Total supplier spend \u00a3104.2m for the nine months\n\u2022 Tarnwell Polymers: \u00a317.9m, 17.2% of spend\n\u2022 Aalton Steel: \u00a321.4m, 20.5% of spend\n\u2022 Sp"
- `[4]` `FY2025_Annual_Report.pdf` p.7–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Segment profit is stated before central costs, which comprise group functions, board costs and share-based payments.\nSegment assets and liabilities are not reported to the chief operating decision maker and are therefore"
- `[5]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[6]` `Internal_Audit_Report_2026.pdf` p.6–7 (section: `None`, verified: `verified`): "5.1 The ERP migration completed in March 2026 created 14 duplicate vendor sub-accounts, three of which were used for trading in the period.\nAccess to the vendor master file is restricted to four users in finance; we foun"
- `[7]` `Internal_Audit_Report_2026.pdf` p.9–10 (section: `None`, verified: `partial`): "Page 9 of 10\nInternal Audit Report \u2014 Procurement and Supplier Payments Kestrelvale Manufacturing Ltd \u00b7 08841267\n| Workstream | Procedures performed | Days | Output |\n| --- | --- | --- | --- |\n| Planning and risk assessme"
- `[8]` `FY2026_Annual_Report.pdf` p.11–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nDividends\nAn interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (\u00a31,240,000).\nThe directors"
- `[9]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `KESTRELVALE MANUFACTURING LTD`, verified: `verified`): "## KESTRELVALE MANUFACTURING LTD\nMinutes of the board of directors\nExtracts for the year ended 31 December 2026, circulated to the board on 8 January 2027.\nThese extracts are not verbatim; they record the resolutions pas"
- `[10]` `Financial_Statements_FY2026.xlsx` p.2–3 (section: `Sheet: Segment Analysis`, verified: `partial`): "## Sheet: Segment Analysis\n| Kestrelvale Manufacturing Ltd |  |  |  |  |\n| --- | --- | --- | --- | --- |\n| Operating segments |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |\n| Segment | Revenue FY2026 | "
- `[11]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Income Statement`, verified: `verified`): "## Sheet: Income Statement\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated income statement |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| L"
- `[12]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "9. Contract management and review Procurement and Compliance Policy Kestrelvale Manufacturing Ltd \u00b7 08841267 Page 4 of 8"
- `[13]` `FY2025_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 12 March 2026\nThis document contains forward-looking statements.\nActual outcomes may differ material"
- `[14]` `Supplier_Agreement_Original_2023.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nFramework Supply Agreement Dated 1 March 2023\n| Reference | Framework Supply Agreement \u2014 Tarnwell Polymers Ltd |\n| --- | --- |\n| Supplier | Tarnwell Polymers Ltd |\n| Supplier number | SUP-00"
- `[15]` `Supplier_Agreement_Revised_2026.docx` p.6–6 (section: `Execution`, verified: `verified`): "## Execution\nExecuted as a deed on 18 June 2026.\nSigned for and on behalf of KESTRELVALE MANUFACTURING LTD\nName: Rebecca Thorne\nPosition: Chief Financial Officer\nSigned for and on behalf of TARNWELL POLYMERS LTD\nName: Ia"
- `[16]` `Product_Technical_Specifications.pdf` p.7–8 (section: `None`, verified: `verified`): "Appendix B \u2014 Declaration of conformity (extract)\nThe declaration supplied with each valve states: the manufacturer (Kestrelvale Manufacturing Ltd, Sheffield); the product description and model; the directive applied (201"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - Yes, the workbook states “Supplier spend is stated on an invoiced basis and reconciles to cost of sales.” [1] — _reason: Evidence contains the exact quoted reconciliation statement._
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c2']`): - The Supplier Spend sheet lists FY2026 spend as £17,940k (Tarnwell Polymers Ltd), £21,360k (Aalton Steel Group), £9,480k (Brightwell Logistics Ltd), £6,220k (Kensington Elastomers Ltd), and £47,880k (All other suppliers, aggregated), totaling £102,880k (£17,940k+£21,360k+£9,480k+£6,220k+£47,880k=£102,880k), and states “Formula: sum of supplier spend; reconciles to cost of sales.” [2] — _reason: _
- `partial` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): - The income statement shows FY2026 cost of sales of -£102,880k, which matches the supplier spend total [11] — _reason: Shows FY2026 cost of sales, but not supplier spend total._
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): - The Q3 2026 review reports total supplier spend of £104.2m for the nine months (a different period) and does not state whether the FY2026 workbook reconciles to the income statement [3] — _reason: Reports £104.2m nine-month spend; no reconciliation statement present._
- `supported` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): - The FY2026 annual report reports FY2026 results but does not state supplier spend workbook reconciliation to the income statement [5] — _reason: Reports FY2026 results but no supplier spend reconciliation statement._
- `unsupported` (verifier=`lexical`, markers=`[7]`, comps=`['c1']`): - The internal audit report states spend analytics were reconciled to the general ledger for three months with no differences above £1,000, but it does not state that the FY2026 supplier spend workbook reconciles to the income statement [7] — _reason: _
- `supported` (verifier=`entailment`, markers=`[9]`, comps=`['c1']`): - The board minutes extracts do not state supplier spend workbook reconciliation to the income statement [9] — _reason: Board minutes extracts contain no reconciliation statement._
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c2']`): - Among named suppliers, Aalton Steel Group accounted for the largest share of FY2026 spend: £21,360k of £102,880k (20.8%) [2] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c2']`): - For comparison, Tarnwell Polymers Ltd was £17,940k (17.4%), Brightwell Logistics Ltd £9,480k (9.2%), Kensington Elastomers Ltd £6,220k (6.0%), and All other suppliers (aggregated) was £47,880k (46.5%); “All other suppliers (aggregated)” is larger than any single named supplier but is an aggregated category, not a single supplier [2] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c2']`): - The FY2025 annual report excerpt does not state FY2026 supplier spend shares [4] — _reason: _
- `supported` (verifier=`entailment`, markers=`[6]`, comps=`['c2']`): - The internal audit report excerpt does not state FY2026 supplier spend shares [6] — _reason: Internal audit excerpt does not mention FY2026 supplier spend shares._
- `supported` (verifier=`entailment`, markers=`[8]`, comps=`['c2']`): - The FY2026 annual report directors’ report excerpt does not state FY2026 supplier spend shares [8] — _reason: Directors’ report excerpt does not mention FY2026 supplier spend shares._
- `supported` (verifier=`entailment`, markers=`[10]`, comps=`['c2']`): - The segment analysis sheet shows segment revenue and operating profit, not FY2026 supplier spend shares [10] — _reason: Segment sheet shows revenue and operating profit, not spend shares._
- `unsupported` (verifier=`lexical`, markers=`[12]`, comps=`['c1', 'c2']`): **Other sources (not answering c1 or c2):** The procurement policy section heading does not provide evidence on workbook reconciliation or FY2026 supplier spend shares [12]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[13]`, comps=`['c1']`): The FY2025 annual report front matter does not provide evidence on workbook reconciliation or FY2026 supplier spend shares [13]. — _reason: Front matter provides no reconciliation or FY2026 spend share evidence._
- `unsupported` (verifier=`lexical`, markers=`[14]`, comps=`['c1', 'c2']`): The 2023 supplier agreement does not provide evidence on workbook reconciliation or FY2026 supplier spend shares [14]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[15]`, comps=`['c1', 'c2']`): The 2026 variation deed execution block does not provide evidence on workbook reconciliation or FY2026 supplier spend shares [15]. — _reason: Execution block provides no reconciliation or FY2026 spend share evidence._
- `unsupported` (verifier=`lexical`, markers=`[16]`, comps=`['c2']`): The product technical specifications do not provide evidence on workbook reconciliation or FY2026 supplier spend shares [16]. — _reason: _

### Q16 (contradiction_version · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `148079.09` (server `148069`) | ret `5214.32` | gen `91193.22` | ver `28108.0`
- **Tokens & Cost:** gen `9917/1029` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `6574/97` (`$0.0` `known_free_tier`) | ledger delta `21635`

**Submitted Prompt:**
```text
Two documents give different figures for the Tarnwell price reduction. Which figure applies, from what date, and which document governs?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 4.0% per deed; dates conflict

- **[c1] Price-reduction figure and effective date (conflicting sources reported):** The 2026 variation deed states: “With effect from the Price Reduction Date, the Charges set out in Schedule 2 to the Original Agreement shall be reduced by 4.0 per cent.” [5]. The provided deed excerpt does not define the “Price Reduction Date” and states the reduction is not retrospective [5]. Board minutes (16 July 2026) state the variation deed with Tarnwell Polymers Ltd was executed on 18 June 2026, revised terms applied from 1 July 2026, and “the price reduction taking effect on 1 August 2026.” [2]. The FY2026 Annual Report states a “4.0% price reduction negotiated with our principal polymer supplier” and that the revised supplier agreement with Tarnwell Polymers Ltd was signed on 18 June 2026, but it does not state the price-reduction effective date [3]. The Internal Audit Report states “the 4.0 per cent reduction agreed in 2026 brings the Charges broadly into line with the market median…” but does not state the effective date [4]. Conflict: the Q3 2026 Business Review states “Variation deed executed 18 June 2026, effective 1 July 2026” and “Price reduction of 4.5% applied to schedule prices,” which conflicts with the 4.0% figure in the deed/minutes/annual report/audit report and with the 1 August 2026 price-reduction date in the board minutes [2] [3] [4] [5] [8].

- **[c2] Which document governs:** The executed variation deed (Supplier_Agreement_Revised_2026.docx) is the contractual instrument that sets the reduced Charges at 4.0% from the “Price Reduction Date” [5]. The board minutes, FY2026 Annual Report, Internal Audit Report, and Q3 Business Review report or summarize the reduction but give conflicting figures/dates; on the available documents, the deed’s 4.0% contractual term governs the price-reduction figure, while the effective date is not fully resolved because the deed excerpt does not define “Price Reduction Date” and the minutes/review conflict (1 August 2026 vs 1 July 2026) [2] [3] [4] [5] [8]. The original 2023 agreement states governing law and jurisdiction for the agreement (“This Agreement and any dispute arising out of or in connection with it are governed by the laws of England and Wales.”) but does not state which document governs this price-reduction figure conflict [6].

- **Other relevant sources (no 2026 price-reduction figure/date stated):** The original 2023 agreement excerpt (Schedule 6 change control, Schedule 7 approved subcontractors, execution) does not state the 2026 Tarnwell price reduction figure or effective date [1]. The Procurement and Compliance Policy covers tendering/single-source rules and does not state the Tarnwell price-reduction figure or effective date [7]. Q3 Business Review Slide 7 reports “Tarnwell Polymers invoiced £4.48m in the quarter” but does not state the price-reduction figure or effective date [9]. The FY2025 Annual Report states negotiations to extend the Tarnwell agreement were at an advanced stage but does not state the 2026 price-reduction figure or effective date [10] [16]. The Internal Audit appendix lists PO samples (including Tarnwell POs) but does not state the price-reduction figure or effective date [11]. Procurement Policy appendices (delegation, tender criteria, records retention) do not state the price-reduction figure or effective date [12]. Product Technical Specifications (KV-440/KV-440X) do not state the price-reduction figure or effective date [13] [14]. The FY2026 supplier spend sheet shows Tarnwell spend and last contract review (18 Jun 2026) but does not state the price-reduction figure or effective date [15].

- **Flagged source conflicts (reported, not resolved):** Internal Audit reports the Tarnwell agreement had “an estimated five-year value of £91.2m” [4], while Q3 Business Review reports “Tarnwell Polymers invoiced £4.48m in the quarter” (different measures, not the same figure) [4] [9]. The Internal Audit appendix lists PO-2026-0412 as “Retrospective PO” and PO-2026-0408 as “None” [11]; the provided Internal Audit page 3 excerpt does not state an opposing polarity for these specific PO lines, so that flagged affirms/negates conflict is not evidenced by the provided excerpts [4] [11].
```

**Citations:**
- `[1]` `Supplier_Agreement_Original_2023.pdf` p.7–8 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Schedule 6 \u2014 Change control\n1  No change to a Specification, a Product, a manufacturing process or a subcontractor may be implemented without a written change request accepted by the Customer.\n2  A change request shall s"
- `[2]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 16 July 2026`, verified: `verified`): "1. Minutes of 18 June 2026 were approved. The Chief Financial Officer confirmed that the variation deed with Tarnwell Polymers Ltd had been executed on 18 June 2026 and that the revised terms applied from 1 July 2026, wi"
- `[3]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[4]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[5]` `Supplier_Agreement_Revised_2026.docx` p.1–2 (section: `3. Reduction in Charges`, verified: `verified`): "## 3. Reduction in Charges\n3.1 With effect from the Price Reduction Date, the Charges set out in Schedule 2 to the Original Agreement shall be reduced by 4.0 per cent.\nThe reduced Charges are set out in Annex 2 to this D"
- `[6]` `Supplier_Agreement_Original_2023.pdf` p.5–5 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "19. Governing law and disputes 19.1  This Agreement and any dispute arising out of or in connection with it are governed by the laws of England and Wales. 19.2  The parties submit to the exclusive jurisdiction of the cou"
- `[7]` `Procurement_and_Compliance_Policy.pdf` p.2–3 (section: `None`, verified: `partial`): "Page 2 of 8\n4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.\n4."
- `[8]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[9]` `Q3_2026_Business_Review.pptx` p.7–7 (section: `Slide 7`, verified: `verified`): "## Slide 7\nDelivery and quality\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 On-time delivery 94.2% in Q3 (target 96%, contractual floor 95%)\n\u2022 Customer defects 310 PPM in Q3 (target \u2264 250)\n\u2022 Two expedited a"
- `[10]` `FY2025_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Polymer seals and valve bodies are sourced principally from Tarnwell Polymers Ltd, which accounted for 19.1% of cost of sales in 2025.\nA sustained interruption at Tarnwell, or an adverse commercial dispute, would affect "
- `[11]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "| PO number | Supplier | Value (\u00a3) | PO date | Invoice date | Exception |\n| --- | --- | --- | --- | --- | --- |\n| PO-2026-0408 | Tarnwell Polymers Ltd | 184,200 | 12 May 2026 | 18 May 2026 | None |\n| PO-2026-0412 | Tarnw"
- `[12]` `Procurement_and_Compliance_Policy.pdf` p.7–8 (section: `None`, verified: `verified`): "Where this summary differs from the operative clause, the operative clause prevails.\nAppendix D \u2014 Delegation of authority\nThe following limits apply to the approval of expenditure and contracts.\nA person may not approve "
- `[13]` `Product_Technical_Specifications.pdf` p.7–7 (section: `None`, verified: `verified`): "Revision Date Change ECN\nA 14 May 2019 Initial release, KV-440 only ECN-0441\nB 4 March 2024 Added 50 mm flanged model; revised seat material ECN-0912\nC 12 September 2026 Added KV-440X; revised derating table; new section"
- `[14]` `Product_Technical_Specifications.pdf` p.2–2 (section: `None`, verified: `verified`): "Model Nominal bore Connection Pressure class Seal\nKV-440-25 25 mm BSPP female PN25 FKM\nKV-440-32 32 mm BSPP female PN25 FKM\nKV-440-40 40 mm BSPP female PN25 FKM\nKV-440-50 50 mm Flanged EN 1092-1 PN25 FKM\nKV-440X-40 40 mm"
- `[15]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[16]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): - **[c1] Price-reduction figure and effective date (conflicting sources reported):** The 2026 variation deed states: “With effect from the Price Reduction Date, the Charges set out in Schedule 2 to the Original Agreement shall be reduced by 4.0 per cent.” [5]. — _reason: _
- `error` (verifier=`entailment`, markers=`[5]`, comps=`['c1', 'c2']`): The provided deed excerpt does not define the “Price Reduction Date” and states the reduction is not retrospective [5]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c1', 'c2']`): Board minutes (16 July 2026) state the variation deed with Tarnwell Polymers Ltd was executed on 18 June 2026, revised terms applied from 1 July 2026, and “the price reduction taking effect on 1 August 2026.” [2]. — _reason: _
- `error` (verifier=`entailment`, markers=`[3]`, comps=`['c1', 'c2']`): The FY2026 Annual Report states a “4.0% price reduction negotiated with our principal polymer supplier” and that the revised supplier agreement with Tarnwell Polymers Ltd was signed on 18 June 2026, but it does not state the price-reduction effective date [3]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[4]`, comps=`['c1', 'c2']`): The Internal Audit Report states “the 4.0 per cent reduction agreed in 2026 brings the Charges broadly into line with the market median…” but does not state the effective date [4]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[2, 3, 4, 5, 8]`, comps=`['c1', 'c2']`): Conflict: the Q3 2026 Business Review states “Variation deed executed 18 June 2026, effective 1 July 2026” and “Price reduction of 4.5% applied to schedule prices,” which conflicts with the 4.0% figure in the deed/minutes/annual report/audit report and with the 1 August 2026 price-reduction date in the board minutes [2] [3] [4] [5] [8]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[5]`, comps=`['c2']`): - **[c2] Which document governs:** The executed variation deed (Supplier_Agreement_Revised_2026.docx) is the contractual instrument that sets the reduced Charges at 4.0% from the “Price Reduction Date” [5]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[2, 3, 4, 5, 8]`, comps=`['c1', 'c2']`): The board minutes, FY2026 Annual Report, Internal Audit Report, and Q3 Business Review report or summarize the reduction but give conflicting figures/dates; on the available documents, the deed’s 4.0% contractual term governs the price-reduction figure, while the effective date is not fully resolved because the deed excerpt does not define “Price Reduction Date” and the minutes/review conflict (1 August 2026 vs 1 July 2026) [2] [3] [4] [5] [8]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[6]`, comps=`['c2']`): The original 2023 agreement states governing law and jurisdiction for the agreement (“This Agreement and any dispute arising out of or in connection with it are governed by the laws of England and Wales.”) but does not state which document governs this price-reduction figure conflict [6]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): - **Other relevant sources (no 2026 price-reduction figure/date stated):** The original 2023 agreement excerpt (Schedule 6 change control, Schedule 7 approved subcontractors, execution) does not state the 2026 Tarnwell price reduction figure or effective date [1]. — _reason: _
- `error` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): The Procurement and Compliance Policy covers tendering/single-source rules and does not state the Tarnwell price-reduction figure or effective date [7]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[9]`, comps=`['c1', 'c2']`): Q3 Business Review Slide 7 reports “Tarnwell Polymers invoiced £4.48m in the quarter” but does not state the price-reduction figure or effective date [9]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[10, 16]`, comps=`['c1']`): The FY2025 Annual Report states negotiations to extend the Tarnwell agreement were at an advanced stage but does not state the 2026 price-reduction figure or effective date [10] [16]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): The Internal Audit appendix lists PO samples (including Tarnwell POs) but does not state the price-reduction figure or effective date [11]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[12]`, comps=`['c1', 'c2']`): Procurement Policy appendices (delegation, tender criteria, records retention) do not state the price-reduction figure or effective date [12]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[13, 14]`, comps=`['c1']`): Product Technical Specifications (KV-440/KV-440X) do not state the price-reduction figure or effective date [13] [14]. — _reason: verification timed out after 20s_
- `supported` (verifier=`entailment`, markers=`[15]`, comps=`['c1']`): The FY2026 supplier spend sheet shows Tarnwell spend and last contract review (18 Jun 2026) but does not state the price-reduction figure or effective date [15]. — _reason: Evidence shows Tarnwell spend/review date and no price-reduction details._
- `supported` (verifier=`entailment`, markers=`[4, 9]`, comps=`['c2']`): - **Flagged source conflicts (reported, not resolved):** Internal Audit reports the Tarnwell agreement had “an estimated five-year value of £91.2m” [4], while Q3 Business Review reports “Tarnwell Polymers invoiced £4.48m in the quarter” (different measures, not the same figure) [4] [9]. — _reason: Both cited figures and sources match the evidence._
- `supported` (verifier=`entailment`, markers=`[11, 4]`, comps=`['c1']`): The Internal Audit appendix lists PO-2026-0412 as “Retrospective PO” and PO-2026-0408 as “None” [11]; the provided Internal Audit page 3 excerpt does not state an opposing polarity for these specific PO lines, so that flagged affirms/negates conflict is not evidenced by the provided excerpts [4] [11]. — _reason: Appendix lists stated exceptions; page 3 excerpt shows no opposing polarity._

### Q17 (contradiction_version · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `91086.38` (server `91091`) | ret `2904.16` | gen `57227.9` | ver `14810.0`
- **Tokens & Cost:** gen `13560/394` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `3032/143` (`$0.0` `known_free_tier`) | ledger delta `21074`

**Submitted Prompt:**
```text
How much notice must Kestrelvale give to terminate the Tarnwell agreement for convenience, and has this changed during 2026?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 90 days; changed to 180

- Original 1 March 2023 Tarnwell agreement: “Either party may terminate this Agreement for convenience by giving not less than 90 days' written notice to the other party. No termination fee is payable.” [2]
- Changed during 2026 (reported): the FY2026 Annual Report states, “The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.” [6]
- The 18 June 2026 board minutes record the same negotiated term: “termination for convenience extended from 90 days to 180 days, with an early termination fee;” [10] [18]
- The provided 18 June 2026 variation deed excerpts confirm the deed varies the 1 March 2023 agreement (effective 1 July 2026) but do not include the termination-for-convenience clause, so the deed text confirming the 180-day notice is not in the provided sources [3] [14]
- The Q3 2026 Business Review reports variation terms (execution/effective date, price reduction, term, liability cap, rebate, audit right) but does not state the termination notice period [11] [19] [24]
- Other FY2026/FY2025 annual report excerpts mention the revised Tarnwell agreement/signing/term but do not state the convenience-termination notice period [1] [5] [13] [21] [25] [26]
- No other provided source states the Tarnwell convenience-termination notice period [4] [7] [8] [9] [12] [15] [16] [17] [20] [22] [23] [27] [28] [29] [30]
```

**Citations:**
- `[1]` `FY2026_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.\nThis is the fourth consecutive year of dividend growth.\nThe board has also approved a \u00a34.2m investment in a th"
- `[2]` `Supplier_Agreement_Original_2023.pdf` p.4–4 (section: `None`, verified: `verified`): "12. Termination 12.1  Either party may terminate this Agreement immediately by written notice if the other commits a material breach that is not remedied within 30 days of notice, or becomes insolvent. 12.2  The Customer"
- `[3]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[4]` `Supplier_Agreement_Original_2023.pdf` p.6–7 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "The quality target is not more than 250 defective parts per million.\n3  The Supplier shall submit a corrective action plan within ten Business Days of a written request following any month in which either target is misse"
- `[5]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"
- `[6]` `FY2026_Annual_Report.pdf` p.4–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.\nDaniel Okafor\nChief E"
- `[7]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[8]` `Internal_Audit_Report_2026.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nInternal Audit Report Procurement and supplier payments \u00b7 Period 1 January to 30 September 2026\n| Reference | Internal Audit Report \u2014 Procurement and Supplier Payments |\n| --- | --- |\n| Repo"
- `[9]` `Product_Technical_Specifications.pdf` p.1–1 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nTechnical Specification KV-440 / KV-440X \u00b7 Document TS-440 \u00b7 Rev C \u00b7 12 September 2026\nReference KV-440 and KV-440X Valve Series \u2014 Technical Specification\nApplies to KV-440 and KV-440X valve"
- `[10]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "extension of the term from 28 February 2028 to 28 February 2031;\na price reduction of 4.5% effective from 1 July 2026;\nreplacement of the flat 0.5% rebate with tiered rebates of 1.0% to 2.0% above \u00a315.0m;\nan increase in "
- `[11]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[12]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[13]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `1. Definitions and interpretation`, verified: `verified`): "## 1. Definitions and interpretation\n1.1 In this Deed, unless the context otherwise requires, words and expressions defined in the Original Agreement have the same meanings when used in this Deed.\n1.2 \u201cEffective Date\u201d me"
- `[15]` `Procurement_and_Compliance_Policy.pdf` p.6–6 (section: `None`, verified: `verified`): "15. Review 15.1 This policy is reviewed at least every 24 months, or earlier if there is a material change in law, organisational structure or risk appetite. 15.2 Proposed changes must be consulted on with the Audit Comm"
- `[16]` `Internal_Audit_Report_2026.pdf` p.4–4 (section: `None`, verified: `verified`): "Criteria.\nClause 8.2 of PRO-PR-004 requires a purchase order to be raised before the supplier's invoice is received, and prohibits payment where there is no matching purchase order.\nCause.\nTwo of the three orders related"
- `[17]` `Product_Technical_Specifications.pdf` p.3–4 (section: `None`, verified: `verified`): "7.1 The table below states the flow coefficient (Cv) at the nominal bore.\nValues are measured at 20 \u00b0C with water and are stated for the fully open position.\nFlow coefficient by nominal bore\nNominal bore KV-440 Cv KV-440"
- `[18]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "1. Variation of the Tarnwell Polymers agreement. The Chief Financial Officer presented the negotiated terms of a variation deed with Tarnwell Polymers Ltd. The principal terms were:"
- `[19]` `Q3_2026_Business_Review.pptx` p.1–1 (section: `Slide 1`, verified: `verified`): "## Slide 1\nQ3 2026 Business Review\nKestrelvale Manufacturing Ltd \u00b7 22 October 2026 \u00b7 Board and senior leadership"
- `[20]` `Financial_Statements_FY2026.xlsx` p.2–2 (section: `Sheet: Cash Flow`, verified: `verified`): "## Sheet: Cash Flow\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated cash flow statement (summary) |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  | "
- `[21]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[22]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[23]` `Supplier_Agreement_Original_2023.pdf` p.7–8 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Schedule 6 \u2014 Change control\n1  No change to a Specification, a Product, a manufacturing process or a subcontractor may be implemented without a written change request accepted by the Customer.\n2  A change request shall s"
- `[24]` `Q3_2026_Business_Review.pptx` p.2–2 (section: `Slide 2`, verified: `verified`): "## Slide 2\nAgenda\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Trading performance \u2014 nine months to September\n\u2022 Segment review\n\u2022 Procurement and the Tarnwell variation\n\u2022 Operational metrics: delivery, qualit"
- `[25]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[26]` `FY2026_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Tarnwell Polymers Ltd supplied 17.4% of the group's cost of sales in 2026.\nThe revised agreement to 2031 reduces contractual uncertainty but does not remove operational dependence.\nDual-tooling now covers 61% of critical"
- `[27]` `Product_Technical_Specifications.pdf` p.7–7 (section: `None`, verified: `verified`): "Revision Date Change ECN\nA 14 May 2019 Initial release, KV-440 only ECN-0441\nB 4 March 2024 Added 50 mm flanged model; revised seat material ECN-0912\nC 12 September 2026 Added KV-440X; revised derating table; new section"
- `[28]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "| PO number | Supplier | Value (\u00a3) | PO date | Invoice date | Exception |\n| --- | --- | --- | --- | --- | --- |\n| PO-2026-0408 | Tarnwell Polymers Ltd | 184,200 | 12 May 2026 | 18 May 2026 | None |\n| PO-2026-0412 | Tarnw"
- `[29]` `Supplier_Agreement_Original_2023.pdf` p.4–4 (section: `None`, verified: `verified`): "13. Force majeure 13.1  Neither party is liable for failure to perform caused by an event beyond its reasonable control, provided it notifies the other within five Business Days and uses reasonable endeavours to mitigate"
- `[30]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "4.1 Supplier onboarding due diligence was performed consistently for all 14 suppliers onboarded during the period, including sanctions screening and bank detail verification by call-back.\n4.2 The contract register remedi"

**Claim Verification:**
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - Original 1 March 2023 Tarnwell agreement: “Either party may terminate this Agreement for convenience by giving not less than 90 days' written notice to the other party. — _reason: _
- `supported` (verifier=`entailment`, markers=`[2]`, comps=`['c1']`): No termination fee is payable.” [2] — _reason: Evidence states no termination fee is payable._
- `supported` (verifier=`entailment`, markers=`[6]`, comps=`['c1']`): - Changed during 2026 (reported): the FY2026 Annual Report states, “The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.” [6] — _reason: Quoted text matches the cited annual report evidence._
- `unsupported` (verifier=`lexical`, markers=`[10, 18]`, comps=`['c1']`): - The 18 June 2026 board minutes record the same negotiated term: “termination for convenience extended from 90 days to 180 days, with an early termination fee;” [10] [18] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[3, 14]`, comps=`['c1']`): - The provided 18 June 2026 variation deed excerpts confirm the deed varies the 1 March 2023 agreement (effective 1 July 2026) but do not include the termination-for-convenience clause, so the deed text confirming the 180-day notice is not in the provided sources [3] [14] — _reason: _
- `supported` (verifier=`entailment`, markers=`[11, 19, 24]`, comps=`['c1']`): - The Q3 2026 Business Review reports variation terms (execution/effective date, price reduction, term, liability cap, rebate, audit right) but does not state the termination notice period [11] [19] [24] — _reason: Listed terms appear; no termination notice period stated._
- `partial` (verifier=`entailment`, markers=`[1, 5, 13, 21, 25, 26]`, comps=`['c1']`): - Other FY2026/FY2025 annual report excerpts mention the revised Tarnwell agreement/signing/term but do not state the convenience-termination notice period [1] [5] [13] [21] [25] [26] — _reason: Some excerpts lack Tarnwell agreement/signing/term mentions._
- `supported` (verifier=`entailment`, markers=`[4, 7, 8, 9, 12, 15, 16, 17, 20, 22, 23, 27, 28, 29, 30]`, comps=`['c1']`): - No other provided source states the Tarnwell convenience-termination notice period [4] [7] [8] [9] [12] [15] [16] [17] [20] [22] [23] [27] [28] [29] [30] — _reason: None of the cited excerpts state the notice period._

### Q18 (contradiction_version · hard)

- **Status:** `failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `127806.3` (server `127801`) | ret `253.54` | gen `63308.32` | ver `22848.0`
- **Tokens & Cost:** gen `5408/888` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `3283/405` (`$0.0` `known_free_tier`) | ledger delta `13948`

**Submitted Prompt:**
```text
Reconcile the procurement saving claimed in the Q3 business review with the executed variation deed. Quantify any difference.

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: £841k claimed; deed silent

- **Q3 2026 Business Review (Slide 5, page 5, “Procurement — Tarnwell variation”) saving claim:** The review states “Price reduction of 4.5% applied to schedule prices”. [4] It states “Annualised saving of £841k versus the pre-variation baseline”. [4] It states “The saving is calculated by applying the negotiated percentage reduction to the annualised run-rate spend of £18.7m at the time of signature.” [4] Calculation (from those figures): £18.7m × 4.5% = £0.8415m (£841.5k), which matches the claimed £841k when rounded to the nearest £1k (difference £0.5k due to rounding). [4]
- **Executed variation deed (Supplier_Agreement_Revised_2026.docx) excerpts provided:** The deed header (page 1, “VARIATION DEED”) states “## VARIATION DEED relating to a Framework Supply Agreement dated 1 March 2023 between KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD Dated 18 June 2026”. [3] The execution block (page 6, “Execution”) states “Executed as a deed on 18 June 2026.” [6] Annex 1 (page 4, “Annex 1 — Compliance audit protocol”) states “3. The Supplier may redact information that is legally privileged or unrelated to the scope.” [2] Annex 3 (page 6, “Annex 3 — Transition obligations”) states “3. The Supplier shall make its technical staff available for knowledge transfer for up to 10 Business Days, at the Supplier's cost where the request follows a termination for cause.” [1]
- **Reconciliation/difference:** The provided deed excerpts do not state a price-reduction percentage, an annualised saving amount, or the £18.7m run-rate baseline. [1] [2] [3] [6] Therefore the Q3 review’s claimed £841k saving cannot be reconciled to a deed-stated saving figure from these sources, and any difference between the review claim and the executed deed cannot be quantified from these sources. [1] [2] [3] [4] [6]

**Conflicting Tarnwell amounts in the Q3 review (reported, not resolved):** Slide 6 (page 6, “Supplier spend”) states “• Total supplier spend £104.2m for the nine months” and “• Tarnwell Polymers: £17.9m, 17.2% of spend”. [5] Slide 7 (page 7, “Delivery and quality”) states “Tarnwell Polymers invoiced £4.48m in the quarter.” [8] These are conflicting/different Tarnwell money figures (£17.9m vs £4.48m) in different periods/measures; neither is the £18.7m run-rate baseline used in the Slide 5 saving calculation. [4] [5] [8]

**Other Q3 review slides (no saving/deed reconciliation figure):** Slide 1 (page 1) states “Q3 2026 Business Review Kestrelvale Manufacturing Ltd · 22 October 2026 · Board and senior leadership”. [14] Slide 2 (page 2, “Agenda”) lists “• Procurement and the Tarnwell variation”. [7] Slide 3 (page 3, “Trading performance”) states “REVENUE (9M) £116.9m”. [13] Slide 4 (page 4, “Segment performance”) states “• Fluid Handling: £55.6m, +4.9%, margin held by surcharge recovery”. [9] Slide 8 (page 8, “Inventory and working capital”) states “• Inventory £19.4m at 30 September, 69 days of cost of sales”. [12] Slide 9 (page 9, “Internal audit remediation”) states “| F-04 | Liability cap | Remediated by deed |”. [11]
```

**Citations:**
- `[1]` `Supplier_Agreement_Revised_2026.docx` p.6–6 (section: `Annex 3 — Transition obligations`, verified: `verified`): "3. The Supplier shall make its technical staff available for knowledge transfer for up to 10 Business Days, at the Supplier's cost where the request follows a termination for cause."
- `[2]` `Supplier_Agreement_Revised_2026.docx` p.4–4 (section: `Annex 1 — Compliance audit protocol`, verified: `verified`): "3. The Supplier may redact information that is legally privileged or unrelated to the scope."
- `[3]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[4]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[5]` `Q3_2026_Business_Review.pptx` p.6–6 (section: `Slide 6`, verified: `verified`): "## Slide 6\nSupplier spend\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Total supplier spend \u00a3104.2m for the nine months\n\u2022 Tarnwell Polymers: \u00a317.9m, 17.2% of spend\n\u2022 Aalton Steel: \u00a321.4m, 20.5% of spend\n\u2022 Sp"
- `[6]` `Supplier_Agreement_Revised_2026.docx` p.6–6 (section: `Execution`, verified: `verified`): "## Execution\nExecuted as a deed on 18 June 2026.\nSigned for and on behalf of KESTRELVALE MANUFACTURING LTD\nName: Rebecca Thorne\nPosition: Chief Financial Officer\nSigned for and on behalf of TARNWELL POLYMERS LTD\nName: Ia"
- `[7]` `Q3_2026_Business_Review.pptx` p.2–2 (section: `Slide 2`, verified: `verified`): "## Slide 2\nAgenda\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Trading performance \u2014 nine months to September\n\u2022 Segment review\n\u2022 Procurement and the Tarnwell variation\n\u2022 Operational metrics: delivery, qualit"
- `[8]` `Q3_2026_Business_Review.pptx` p.7–7 (section: `Slide 7`, verified: `verified`): "## Slide 7\nDelivery and quality\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 On-time delivery 94.2% in Q3 (target 96%, contractual floor 95%)\n\u2022 Customer defects 310 PPM in Q3 (target \u2264 250)\n\u2022 Two expedited a"
- `[9]` `Q3_2026_Business_Review.pptx` p.4–4 (section: `Slide 4`, verified: `verified`): "## Slide 4\nSegment performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Fluid Handling: \u00a355.6m, +4.9%, margin held by surcharge recovery\n\u2022 Precision Seals: \u00a330.4m, +2.8%, KV-440X launch costs absorbed\n\u2022 "
- `[11]` `Q3_2026_Business_Review.pptx` p.9–9 (section: `Slide 9`, verified: `verified`): "## Slide 9\nInternal audit remediation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n| Ref | Finding | Status |\n| --- | --- | --- |\n| F-01 | Contract not tendered | Business case due Apr 2027 |\n| F-02 | Rebate a"
- `[12]` `Q3_2026_Business_Review.pptx` p.8–8 (section: `Slide 8`, verified: `verified`): "## Slide 8\nInventory and working capital\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Inventory \u00a319.4m at 30 September, 69 days of cost of sales\n\u2022 FFKM buffer of \u00a31.8m held ahead of the supplier shutdown\n\u2022 R"
- `[13]` `Q3_2026_Business_Review.pptx` p.3–3 (section: `Slide 3`, verified: `verified`): "## Slide 3\nTrading performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\nREVENUE (9M)\n\u00a3116.9m\n+6.1% vs prior year\nGROSS MARGIN\n34.1%\n\u2212104 bps\nOPERATING PROFIT (9M)\n\u00a39.8m\n\u22127.4%\nORDER INTAKE\n\u00a3124.6m\n+8.7%\nORD"
- `[14]` `Q3_2026_Business_Review.pptx` p.1–1 (section: `Slide 1`, verified: `verified`): "## Slide 1\nQ3 2026 Business Review\nKestrelvale Manufacturing Ltd \u00b7 22 October 2026 \u00b7 Board and senior leadership"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): - **Q3 2026 Business Review (Slide 5, page 5, “Procurement — Tarnwell variation”) saving claim:** The review states “Price reduction of 4.5% applied to schedule prices”. [4] — _reason: Slide 5 explicitly states the 4.5% price reduction._
- `supported` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): It states “Annualised saving of £841k versus the pre-variation baseline”. [4] — _reason: Slide 5 explicitly states £841k annualised saving._
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c1']`): It states “The saving is calculated by applying the negotiated percentage reduction to the annualised run-rate spend of £18.7m at the time of signature.” [4] Calculation (from those figures): £18.7m × 4.5% = £0.8415m (£841.5k), which matches the claimed £841k when rounded to the nearest £1k (difference £0.5k due to rounding). [4] — _reason: _
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): - **Executed variation deed (Supplier_Agreement_Revised_2026.docx) excerpts provided:** The deed header (page 1, “VARIATION DEED”) states “## VARIATION DEED relating to a Framework Supply Agreement dated 1 March 2023 between KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD Dated 18 June 2026”. [3] — _reason: Deed header matches the quoted text exactly._
- `unsupported` (verifier=`lexical`, markers=`[6]`, comps=`['c1']`): The execution block (page 6, “Execution”) states “Executed as a deed on 18 June 2026.” [6] Annex 1 (page 4, “Annex 1 — Compliance audit protocol”) states “3. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c1']`): The Supplier may redact information that is legally privileged or unrelated to the scope.” [2] Annex 3 (page 6, “Annex 3 — Transition obligations”) states “3. — _reason: _
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): The Supplier shall make its technical staff available for knowledge transfer for up to 10 Business Days, at the Supplier's cost where the request follows a termination for cause.” [1] — _reason: Evidence contains the quoted knowledge transfer clause._
- `unsupported` (verifier=`lexical`, markers=`[1, 2, 3, 6]`, comps=`['c1']`): - **Reconciliation/difference:** The provided deed excerpts do not state a price-reduction percentage, an annualised saving amount, or the £18.7m run-rate baseline. [1] [2] [3] [6] — _reason: _
- `supported` (verifier=`entailment`, markers=`[1, 2, 3, 4, 6]`, comps=`['c1']`): Therefore the Q3 review’s claimed £841k saving cannot be reconciled to a deed-stated saving figure from these sources, and any difference between the review claim and the executed deed cannot be quantified from these sources. [1] [2] [3] [4] [6] — _reason: Sources show review saving but no deed-stated saving figure._
- `supported` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): **Conflicting Tarnwell amounts in the Q3 review (reported, not resolved):** Slide 6 (page 6, “Supplier spend”) states “• Total supplier spend £104.2m for the nine months” and “• Tarnwell Polymers: £17.9m, 17.2% of spend”. [5] — _reason: Slide 6 states both quoted spend figures._
- `supported` (verifier=`entailment`, markers=`[8, 4, 5]`, comps=`['c1']`): Slide 7 (page 7, “Delivery and quality”) states “Tarnwell Polymers invoiced £4.48m in the quarter.” [8] These are conflicting/different Tarnwell money figures (£17.9m vs £4.48m) in different periods/measures; neither is the £18.7m run-rate baseline used in the Slide 5 saving calculation. [4] [5] [8] — _reason: Evidence shows £4.48m, £17.9m, and £18.7m in different contexts._
- `supported` (verifier=`entailment`, markers=`[14]`, comps=`['c1']`): **Other Q3 review slides (no saving/deed reconciliation figure):** Slide 1 (page 1) states “Q3 2026 Business Review Kestrelvale Manufacturing Ltd · 22 October 2026 · Board and senior leadership”. [14] — _reason: Slide 1 matches the quoted title and date line._
- `supported` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): Slide 2 (page 2, “Agenda”) lists “• Procurement and the Tarnwell variation”. [7] — _reason: Slide 2 agenda includes the quoted bullet._
- `supported` (verifier=`entailment`, markers=`[13]`, comps=`['c1']`): Slide 3 (page 3, “Trading performance”) states “REVENUE (9M) £116.9m”. [13] — _reason: Slide 3 shows revenue (9M) £116.9m._
- `supported` (verifier=`entailment`, markers=`[9]`, comps=`['c1']`): Slide 4 (page 4, “Segment performance”) states “• Fluid Handling: £55.6m, +4.9%, margin held by surcharge recovery”. [9] — _reason: Slide 4 includes the quoted Fluid Handling bullet._
- `supported` (verifier=`entailment`, markers=`[12]`, comps=`['c1']`): Slide 8 (page 8, “Inventory and working capital”) states “• Inventory £19.4m at 30 September, 69 days of cost of sales”. [12] — _reason: Slide 8 states the quoted inventory figure._
- `supported` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): Slide 9 (page 9, “Internal audit remediation”) states “| F-04 | Liability cap | Remediated by deed |”. [11] — _reason: Evidence shows the exact F-04 row on Slide 9._

### Q19 (contradiction_version · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `136374.1` (server `136363`) | ret `4896.16` | gen `82795.35` | ver `29059.0`
- **Tokens & Cost:** gen `8455/913` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `5363/583` (`$0.0` `known_free_tier`) | ledger delta `18981`

**Submitted Prompt:**
```text
A new supplier contract was signed on 12 March 2026 with an estimated annual value of £200,000. Which competitive-tender threshold applied, and does the answer change for the 2023 Tarnwell agreement?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: £150,000; Tarnwell differs

**[c1] Which competitive-tender threshold applied (new contract signed 12 March 2026, estimated annual value £200,000)?**
- Procurement and Compliance Policy PRO-PR-004 v4.2 (effective 1 January 2026) states: “All contracts with an estimated annual value of £150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.” [7]
- The policy document control confirms v4.2 was effective 1 January 2026 and notes “Reduced tender threshold…” [15]
- Board minutes (18 June 2026) confirm “the revised policy (version 4.2) had been in force since 1 January 2026 and that the tender threshold was now £150,000.” [5]
- The internal audit report states the same criterion: “Clause 4.1 of PRO-PR-004 requires a competitive tender for contracts with an estimated annual value of £150,000 or more.” [6]
- Because £200,000 is at or above the £150,000 threshold, the £150,000 competitive-tender threshold applied to this new 12 March 2026 contract (subject to any approved exception, not stated in the sources). [5] [6] [7]
- Conflicting figures reported (different items, not a conflicting tender threshold): the FY2026 Annual Report states “raises the liability cap from £250,000 to §750,000” and “tiers of 1.0% to 2.0% above £15.0m of annual spend” for the revised Tarnwell agreement. [4] The sources do not state any different competitive-tender threshold figure. [4] [5] [6] [7]
- [1] shows only the “4. Competitive tendering” heading and does not state the threshold amount. [1]
- [3] (FY2025 Annual Report excerpts) does not state the competitive-tender threshold. [3]
- [9] defines “Single source” as an award without competitive tender but does not state the tender threshold amount. [9]
- [11] defines “Estimated annual value” and “Single source” but does not state the tender threshold amount. [11]

**[c2] Does the answer change for the 2023 Tarnwell agreement?**
- Yes, the answer changes. [5] [6] [7]
- The original Tarnwell agreement commenced 1 March 2023 and continued until 28 February 2028 unless terminated earlier. [10] It was signed on 1 March 2023. [2]
- The internal audit report states the Tarnwell agreement (estimated five-year value £91.2m) had not been subject to competitive tender since 2019 and “The agreement dated 1 March 2023 was awarded as a single-source continuation.” [6]
- Policy v4.2 states: “Contracts awarded before the effective date of this policy remain valid. They must be brought into compliance with this policy at the next renewal, extension or material variation, whichever is earlier.” [7]
- Board minutes state “the 2023 agreement predated the policy and that compliance would be assessed at the next variation.” [5]
- The 18 June 2026 variation deed relates to the 1 March 2023 agreement. [8] Its provided excerpts show a price reduction but do not state tender-threshold compliance. [16]
- The FY2025 Annual Report states the Tarnwell agreement ran to 28 February 2028 and negotiations to extend were at an advanced stage. [13]
- The FY2026 Annual Report describes revised Tarnwell terms but does not state which tender threshold applied to the 2023 award. [4]
- The prior threshold figure in force on 1 March 2023 is not stated in the provided sources (v3.1 was effective 1 March 2023, but its threshold amount is not shown). [15]
- [12] (internal audit workstream appendix) does not state the threshold applicable to the 2023 Tarnwell agreement. [12]
- [14] (2023 agreement confidentiality clause) does not state the competitive-tender threshold. [14]
```

**Citations:**
- `[1]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "4. Competitive tendering"
- `[2]` `Supplier_Agreement_Original_2023.pdf` p.7–8 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Schedule 6 \u2014 Change control\n1  No change to a Specification, a Product, a manufacturing process or a subcontractor may be implemented without a written change request accepted by the Customer.\n2  A change request shall s"
- `[3]` `FY2025_Annual_Report.pdf` p.7–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Segment profit is stated before central costs, which comprise group functions, board costs and share-based payments.\nSegment assets and liabilities are not reported to the chief operating decision maker and are therefore"
- `[4]` `FY2026_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.\nThis is the fourth consecutive year of dividend growth.\nThe board has also approved a \u00a34.2m investment in a th"
- `[5]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "3. Procurement policy. The Head of Procurement confirmed that the revised policy (version 4.2) had been in force since 1 January 2026 and that the tender threshold was now \u00a3150,000. The board noted that the 2023 agreemen"
- `[6]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[7]` `Procurement_and_Compliance_Policy.pdf` p.2–3 (section: `None`, verified: `partial`): "Page 2 of 8\n4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.\n4."
- `[8]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[9]` `Internal_Audit_Report_2026.pdf` p.8–9 (section: `None`, verified: `verified`): "| Term | Meaning |\n| --- | --- |\n| CFO | Chief Financial Officer |\n| Critical component | A component designated in Appendix A of PRO-PR-004 |\n| DAP / DDP | Incoterms 2020 delivery terms (delivered at place / delivered d"
- `[10]` `Supplier_Agreement_Original_2023.pdf` p.2–2 (section: `None`, verified: `verified`): "3. Term 3.1  This Agreement commences on 1 March 2023 and, unless terminated earlier in accordance with clause 12, continues until 28 February 2028. 3.2  The parties shall meet not later than six months before the expiry"
- `[11]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "3.1 \u201cContract\u201d means any agreement, purchase order or standing arrangement under which the group becomes liable to pay a supplier, including renewals and extensions.\n3.2 \u201cCritical component\u201d means a component listed in A"
- `[12]` `Internal_Audit_Report_2026.pdf` p.9–10 (section: `None`, verified: `partial`): "Page 9 of 10\nInternal Audit Report \u2014 Procurement and Supplier Payments Kestrelvale Manufacturing Ltd \u00b7 08841267\n| Workstream | Procedures performed | Days | Output |\n| --- | --- | --- | --- |\n| Planning and risk assessme"
- `[13]` `FY2025_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Polymer seals and valve bodies are sourced principally from Tarnwell Polymers Ltd, which accounted for 19.1% of cost of sales in 2025.\nA sustained interruption at Tarnwell, or an adverse commercial dispute, would affect "
- `[14]` `Supplier_Agreement_Original_2023.pdf` p.5–5 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "15. Confidentiality 15.1  Each party shall keep confidential all information disclosed by the other that is marked confidential or would reasonably be understood to be confidential, and shall use it only for the purposes"
- `[15]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[16]` `Supplier_Agreement_Revised_2026.docx` p.1–2 (section: `3. Reduction in Charges`, verified: `verified`): "## 3. Reduction in Charges\n3.1 With effect from the Price Reduction Date, the Charges set out in Schedule 2 to the Original Agreement shall be reduced by 4.0 per cent.\nThe reduced Charges are set out in Annex 2 to this D"

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[7]`, comps=`['c1']`): - Procurement and Compliance Policy PRO-PR-004 v4.2 (effective 1 January 2026) states: “All contracts with an estimated annual value of £150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.” [7] — _reason: _
- `supported` (verifier=`entailment`, markers=`[15]`, comps=`['c1']`): - The policy document control confirms v4.2 was effective 1 January 2026 and notes “Reduced tender threshold…” [15] — _reason: Evidence shows v4.2 effective 1 Jan 2026 and reduced tender threshold._
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): - Board minutes (18 June 2026) confirm “the revised policy (version 4.2) had been in force since 1 January 2026 and that the tender threshold was now £150,000.” [5] — _reason: _
- `supported` (verifier=`entailment`, markers=`[6]`, comps=`['c1']`): - The internal audit report states the same criterion: “Clause 4.1 of PRO-PR-004 requires a competitive tender for contracts with an estimated annual value of £150,000 or more.” [6] — _reason: Evidence contains the quoted clause 4.1 tender requirement._
- `unsupported` (verifier=`lexical`, markers=`[5, 6, 7]`, comps=`['c1']`): - Because £200,000 is at or above the £150,000 threshold, the £150,000 competitive-tender threshold applied to this new 12 March 2026 contract (subject to any approved exception, not stated in the sources). [5] [6] [7] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c1', 'c2']`): - Conflicting figures reported (different items, not a conflicting tender threshold): the FY2026 Annual Report states “raises the liability cap from £250,000 to §750,000” and “tiers of 1.0% to 2.0% above £15.0m of annual spend” for the revised Tarnwell agreement. [4] — _reason: _
- `supported` (verifier=`entailment`, markers=`[4, 5, 6, 7]`, comps=`['c1']`): The sources do not state any different competitive-tender threshold figure. [4] [5] [6] [7] — _reason: All cited passages state £150,000; no different threshold appears._
- `unsupported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - [1] shows only the “4. — _reason: Evidence shows full heading '4. Competitive tendering', not only '4.'_
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): Competitive tendering” heading and does not state the threshold amount. [1] — _reason: Evidence is only the heading with no threshold amount._
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): - [3] (FY2025 Annual Report excerpts) does not state the competitive-tender threshold. [3] — _reason: Excerpt contains no competitive-tender threshold figure._
- `supported` (verifier=`entailment`, markers=`[9]`, comps=`['c1']`): - [9] defines “Single source” as an award without competitive tender but does not state the tender threshold amount. [9] — _reason: Defines single source as stated; no threshold amount given._
- `supported` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): - [11] defines “Estimated annual value” and “Single source” but does not state the tender threshold amount. [11] — _reason: Defines both terms; no tender threshold amount stated._
- `unsupported` (verifier=`entailment`, markers=`[5, 6, 7]`, comps=`['c1', 'c2']`): - Yes, the answer changes. [5] [6] [7] — _reason: Evidence states threshold details, not that an answer changes._
- `supported` (verifier=`entailment`, markers=`[10]`, comps=`['c2']`): - The original Tarnwell agreement commenced 1 March 2023 and continued until 28 February 2028 unless terminated earlier. [10] — _reason: Evidence states commencement 1 March 2023 and end 28 February 2028._
- `supported` (verifier=`entailment`, markers=`[2]`, comps=`['c2']`): It was signed on 1 March 2023. [2] — _reason: Execution section shows both signatures dated 1 March 2023._
- `supported` (verifier=`entailment`, markers=`[6]`, comps=`['c2']`): - The internal audit report states the Tarnwell agreement (estimated five-year value £91.2m) had not been subject to competitive tender since 2019 and “The agreement dated 1 March 2023 was awarded as a single-source continuation.” [6] — _reason: Evidence states £91.2m, no tender since 2019, single-source continuation._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): - Policy v4.2 states: “Contracts awarded before the effective date of this policy remain valid. — _reason: _
- `supported` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): They must be brought into compliance with this policy at the next renewal, extension or material variation, whichever is earlier.” [7] — _reason: Evidence states contracts must comply at next renewal, extension, or material variation._
- `supported` (verifier=`entailment`, markers=`[5]`, comps=`['c2']`): - Board minutes state “the 2023 agreement predated the policy and that compliance would be assessed at the next variation.” [5] — _reason: Board minutes contain the quoted statement verbatim._
- `supported` (verifier=`entailment`, markers=`[8]`, comps=`['c2']`): - The 18 June 2026 variation deed relates to the 1 March 2023 agreement. [8] — _reason: Variation deed is dated 18 June 2026 and relates to 1 March 2023 agreement._
- `supported` (verifier=`entailment`, markers=`[16]`, comps=`['c1']`): Its provided excerpts show a price reduction but do not state tender-threshold compliance. [16] — _reason: Excerpt shows 4% price reduction and no tender-threshold compliance mention._
- `supported` (verifier=`entailment`, markers=`[13]`, comps=`['c2']`): - The FY2025 Annual Report states the Tarnwell agreement ran to 28 February 2028 and negotiations to extend were at an advanced stage. [13] — _reason: Report states agreement runs to 28 Feb 2028 and extension talks advanced._
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c1', 'c2']`): - The FY2026 Annual Report describes revised Tarnwell terms but does not state which tender threshold applied to the 2023 award. [4] — _reason: _
- `supported` (verifier=`entailment`, markers=`[15]`, comps=`['c2']`): - The prior threshold figure in force on 1 March 2023 is not stated in the provided sources (v3.1 was effective 1 March 2023, but its threshold amount is not shown). [15] — _reason: Source shows v3.1 effective 1 March 2023 but no threshold figure._
- `unsupported` (verifier=`lexical`, markers=`[12]`, comps=`['c2']`): - [12] (internal audit workstream appendix) does not state the threshold applicable to the 2023 Tarnwell agreement. [12] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[14]`, comps=`['c1']`): - [14] (2023 agreement confidentiality clause) does not state the competitive-tender threshold. [14] — _reason: _

### Q20 (contradiction_version · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `127017.2` (server `127003`) | ret `2804.05` | gen `81512.73` | ver `20014.0`
- **Tokens & Cost:** gen `14210/819` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `5462/0` (`$0.0` `known_free_tier`) | ledger delta `24361`

**Submitted Prompt:**
```text
A product liability incident involving Tarnwell components occurred on 15 June 2026. Which liability cap applies to that incident?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: £250,000 applies (15 June 2026)

- **Cap applicable to a 15 June 2026 incident (reported):** The internal audit report states “The liability cap in the original Tarnwell agreement was £250,000.” [4] It states “The variation deed dated 18 June 2026 raises the cap to £750,000 with effect from 1 July 2026.” [4] It states “For the period 1 January to 30 June 2026 the group retained less contractual protection than its own policy requires.” [4] Board minutes (12 February 2026) record an exception covering “retention of the existing £250,000 liability cap in the period before the deed takes effect, which is below the £500,000 floor in clause 6.4 for critical components.” [18] The exception register records EX-2026-03 as “Single-source continuation and sub-floor liability / cap, Tarnwell Polymers Ltd” with expiry “30 Jun 2026 (lapsed / on deed)”. [28] Board minutes (16 July 2026) state “the variation deed with Tarnwell Polymers Ltd had been executed on 18 June 2026 and that the revised terms applied from 1 July 2026, with the price reduction taking effect on 1 August 2026.” [10] On these sources, 15 June 2026 falls before the 1 July 2026 effective date, so the £250,000 cap is the one indicated for that incident; the £750,000 cap is indicated from 1 July 2026. [4] [10] [18] [28]

- **Conflicting/competing figures (both reported, not resolved by guessing):** The Q3 2026 Business Review states “Variation deed executed 18 June 2026, effective 1 July 2026” and “liability cap raised to £750k”. [2] The internal audit report states the original cap was £250,000 and the deed raises it to £750,000 with effect from 1 July 2026. [4] The provided variation deed excerpts do not contain the liability-cap clause or amount, so the executed deed text cannot be quoted to confirm which cap clause applied on 15 June 2026. [1] [14] [24]

- **Other relevant documents:** The FY2026 Annual Report states the revised Tarnwell agreement “raises the liability cap” but does not state the amount or the 15 June 2026 position. [5] The 18 June 2026 board minutes state principal terms were presented but the provided excerpt does not show the liability-cap term. [23] The procurement policy (v4.2, effective 1 January 2026) sets a policy floor of £500,000 for critical components (including polymer seals and valve bodies), which is a policy requirement and not the contractual cap for this incident. [8] [15] The original 2023 agreement excerpts provided do not contain a liability-cap clause. [3] [6] [21] [25] The FY2025 Annual Report excerpts do not state the Tarnwell liability cap. [7] [12] The FY2026 auditor report does not state the Tarnwell liability cap. [13] The internal audit workstream/PO appendices do not state the liability cap. [16] [27] The internal audit planning excerpt does not state the liability cap. [22] The FY2026 Annual Report operating/governance excerpts do not state the liability cap. [26] [29] The product technical specifications do not state the liability cap. [9] [17] The supplier spend and cash flow sheets do not state the liability cap. [11] [20] The Q3 review title and delivery/quality slides do not state the liability cap. [19] [30]
```

**Citations:**
- `[1]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[2]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[3]` `Supplier_Agreement_Original_2023.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nFramework Supply Agreement Dated 1 March 2023\n| Reference | Framework Supply Agreement \u2014 Tarnwell Polymers Ltd |\n| --- | --- |\n| Supplier | Tarnwell Polymers Ltd |\n| Supplier number | SUP-00"
- `[4]` `Internal_Audit_Report_2026.pdf` p.4–4 (section: `None`, verified: `verified`): "Criteria.\nClause 8.2 of PRO-PR-004 requires a purchase order to be raised before the supplier's invoice is received, and prohibits payment where there is no matching purchase order.\nCause.\nTwo of the three orders related"
- `[5]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[6]` `Supplier_Agreement_Original_2023.pdf` p.7–8 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Schedule 6 \u2014 Change control\n1  No change to a Specification, a Product, a manufacturing process or a subcontractor may be implemented without a written change request accepted by the Customer.\n2  A change request shall s"
- `[7]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"
- `[8]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[9]` `Product_Technical_Specifications.pdf` p.1–1 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nTechnical Specification KV-440 / KV-440X \u00b7 Document TS-440 \u00b7 Rev C \u00b7 12 September 2026\nReference KV-440 and KV-440X Valve Series \u2014 Technical Specification\nApplies to KV-440 and KV-440X valve"
- `[10]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 16 July 2026`, verified: `verified`): "1. Minutes of 18 June 2026 were approved. The Chief Financial Officer confirmed that the variation deed with Tarnwell Polymers Ltd had been executed on 18 June 2026 and that the revised terms applied from 1 July 2026, wi"
- `[11]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[12]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[13]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `Recitals`, verified: `verified`): "## Recitals\n(A) The parties entered into a Framework Supply Agreement dated 1 March 2023 (the \u201cOriginal Agreement\u201d) under which the Supplier supplies polymer seals and valve bodies to the Customer.\n(B) The Original Agree"
- `[15]` `Procurement_and_Compliance_Policy.pdf` p.7–7 (section: `None`, verified: `verified`): "Procurement and Compliance Policy Kestrelvale Manufacturing Ltd \u00b7 08841267\nAppendix A \u2014 Critical components\nThe following categories are designated critical components for the purposes of clause 6.4.\nThe list is maintain"
- `[16]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "| PO number | Supplier | Value (\u00a3) | PO date | Invoice date | Exception |\n| --- | --- | --- | --- | --- | --- |\n| PO-2026-0408 | Tarnwell Polymers Ltd | 184,200 | 12 May 2026 | 18 May 2026 | None |\n| PO-2026-0412 | Tarnw"
- `[17]` `Product_Technical_Specifications.pdf` p.7–7 (section: `None`, verified: `verified`): "Revision Date Change ECN\nA 14 May 2019 Initial release, KV-440 only ECN-0441\nB 4 March 2024 Added 50 mm flanged model; revised seat material ECN-0912\nC 12 September 2026 Added KV-440X; revised derating table; new section"
- `[18]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "4. Procurement exception EX-2026-03. The Head of Procurement presented a request under clause 7 of PRO-PR-004 for an exception covering (a) the continuation of single-source supply from Tarnwell Polymers Ltd pending exec"
- `[19]` `Q3_2026_Business_Review.pptx` p.1–1 (section: `Slide 1`, verified: `verified`): "## Slide 1\nQ3 2026 Business Review\nKestrelvale Manufacturing Ltd \u00b7 22 October 2026 \u00b7 Board and senior leadership"
- `[20]` `Financial_Statements_FY2026.xlsx` p.2–2 (section: `Sheet: Cash Flow`, verified: `verified`): "## Sheet: Cash Flow\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated cash flow statement (summary) |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  | "
- `[21]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "8. Volume rebate Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267 Page 3 of 8"
- `[22]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[23]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "1. Variation of the Tarnwell Polymers agreement. The Chief Financial Officer presented the negotiated terms of a variation deed with Tarnwell Polymers Ltd. The principal terms were:"
- `[24]` `Supplier_Agreement_Revised_2026.docx` p.6–6 (section: `Execution`, verified: `verified`): "## Execution\nExecuted as a deed on 18 June 2026.\nSigned for and on behalf of KESTRELVALE MANUFACTURING LTD\nName: Rebecca Thorne\nPosition: Chief Financial Officer\nSigned for and on behalf of TARNWELL POLYMERS LTD\nName: Ia"
- `[25]` `Supplier_Agreement_Original_2023.pdf` p.6–6 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267\nSchedule 1 \u2014 Products\n| Product code | Description | Material | Nominal bore |\n| --- | --- | --- | --- |\n| TAR-SEAL-220-25 | PS-"
- `[26]` `FY2026_Annual_Report.pdf` p.4–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.\nDaniel Okafor\nChief E"
- `[27]` `Internal_Audit_Report_2026.pdf` p.9–10 (section: `None`, verified: `partial`): "Page 9 of 10\nInternal Audit Report \u2014 Procurement and Supplier Payments Kestrelvale Manufacturing Ltd \u00b7 08841267\n| Workstream | Procedures performed | Days | Output |\n| --- | --- | --- | --- |\n| Planning and risk assessme"
- `[28]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "The exception register contained four live entries at 30 September 2026.\nThe extract below records the entries relevant to this review.\nEach entry records the clause departed from, the approver and the expiry date.\n| Ref"
- `[29]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[30]` `Q3_2026_Business_Review.pptx` p.7–7 (section: `Slide 7`, verified: `verified`): "## Slide 7\nDelivery and quality\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 On-time delivery 94.2% in Q3 (target 96%, contractual floor 95%)\n\u2022 Customer defects 310 PPM in Q3 (target \u2264 250)\n\u2022 Two expedited a"

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[4, 18, 28]`, comps=`['c1']`): - **Cap applicable to a 15 June 2026 incident (reported):** The internal audit report states “The liability cap in the original Tarnwell agreement was £250,000.” [4] It states “The variation deed dated 18 June 2026 raises the cap to £750,000 with effect from 1 July 2026.” [4] It states “For the period 1 January to 30 June 2026 the group retained less contractual protection than its own policy requires.” [4] Board minutes (12 February 2026) record an exception covering “retention of the existing £250,000 liability cap in the period before the deed takes effect, which is below the £500,000 floor in clause 6.4 for critical components.” [18] The exception register records EX-2026-03 as “Single-source continuation and sub-floor liability / cap, Tarnwell Polymers Ltd” with expiry “30 Jun 2026 (lapsed / on deed)”. [28] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[10, 4, 18, 28]`, comps=`['c1']`): Board minutes (16 July 2026) state “the variation deed with Tarnwell Polymers Ltd had been executed on 18 June 2026 and that the revised terms applied from 1 July 2026, with the price reduction taking effect on 1 August 2026.” [10] On these sources, 15 June 2026 falls before the 1 July 2026 effective date, so the £250,000 cap is the one indicated for that incident; the £750,000 cap is indicated from 1 July 2026. [4] [10] [18] [28] — _reason: _
- `error` (verifier=`entailment`, markers=`[2]`, comps=`['c1']`): - **Conflicting/competing figures (both reported, not resolved by guessing):** The Q3 2026 Business Review states “Variation deed executed 18 June 2026, effective 1 July 2026” and “liability cap raised to £750k”. [2] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): The internal audit report states the original cap was £250,000 and the deed raises it to £750,000 with effect from 1 July 2026. [4] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[1, 14, 24]`, comps=`['c1']`): The provided variation deed excerpts do not contain the liability-cap clause or amount, so the executed deed text cannot be quoted to confirm which cap clause applied on 15 June 2026. [1] [14] [24] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): - **Other relevant documents:** The FY2026 Annual Report states the revised Tarnwell agreement “raises the liability cap” but does not state the amount or the 15 June 2026 position. [5] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[23]`, comps=`['c1']`): The 18 June 2026 board minutes state principal terms were presented but the provided excerpt does not show the liability-cap term. [23] — _reason: _
- `error` (verifier=`entailment`, markers=`[8, 15]`, comps=`['c1']`): The procurement policy (v4.2, effective 1 January 2026) sets a policy floor of £500,000 for critical components (including polymer seals and valve bodies), which is a policy requirement and not the contractual cap for this incident. [8] [15] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3, 6, 21, 25]`, comps=`['c1']`): The original 2023 agreement excerpts provided do not contain a liability-cap clause. [3] [6] [21] [25] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7, 12]`, comps=`['c1']`): The FY2025 Annual Report excerpts do not state the Tarnwell liability cap. [7] [12] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[13]`, comps=`['c1']`): The FY2026 auditor report does not state the Tarnwell liability cap. [13] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[16, 27]`, comps=`['c1']`): The internal audit workstream/PO appendices do not state the liability cap. [16] [27] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[22]`, comps=`['c1']`): The internal audit planning excerpt does not state the liability cap. [22] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[26, 29]`, comps=`['c1']`): The FY2026 Annual Report operating/governance excerpts do not state the liability cap. [26] [29] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[9, 17]`, comps=`['c1']`): The product technical specifications do not state the liability cap. [9] [17] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[11, 20]`, comps=`['c1']`): The supplier spend and cash flow sheets do not state the liability cap. [11] [20] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[19, 30]`, comps=`['c1']`): The Q3 review title and delivery/quality slides do not state the liability cap. [19] [30] — _reason: verification timed out after 20s_

### Q21 (unanswerable · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `65986.82` (server `65969`) | ret `2790.42` | gen `25687.33` | ver `9999.0`
- **Tokens & Cost:** gen `13733/154` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `1962/135` (`$0.0` `known_free_tier`) | ledger delta `19603`

**Submitted Prompt:**
```text
Who was the engagement partner responsible for signing Kestrelvale's FY2026 audit opinion?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not stated in sources

The provided FY2026 Annual Report excerpt includes the independent auditor’s report heading and opinion section, but it does not show the signature block or name an engagement partner. [21]
The FY2025 auditor’s report excerpt shows Harrowgate Audit LLP as statutory auditor in Sheffield, dated 12 March 2026, but it also does not name an engagement partner. [1]
The FY2026 governance disclosures state that the Audit Committee reviewed the external auditor’s independence and recommended reappointment, but they do not identify the engagement partner. [13]
The provided documents do not contain the name of the engagement partner responsible for signing Kestrelvale’s FY2026 audit opinion. [1] [13] [21]
```

**Citations:**
- `[1]` `FY2025_Annual_Report.pdf` p.14–16 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We believe that the audit evidence we have obtained is sufficient and appropriate to provide a basis for our opinion.\nKey audit matters\nValuation of inventories.\nInventories of \u00a317.3m include slow-moving and obsolete com"
- `[13]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[21]` `FY2026_Annual_Report.pdf` p.11–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nDividends\nAn interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (\u00a31,240,000).\nThe directors"

**Claim Verification:**
- `unsupported` (verifier=`entailment`, markers=`[21]`, comps=`['c1']`): The provided FY2026 Annual Report excerpt includes the independent auditor’s report heading and opinion section, but it does not show the signature block or name an engagement partner. [21] — _reason: Evidence lacks auditor report heading/opinion section; only directors' report shown._
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): The FY2025 auditor’s report excerpt shows Harrowgate Audit LLP as statutory auditor in Sheffield, dated 12 March 2026, but it also does not name an engagement partner. [1] — _reason: Evidence shows Harrowgate Audit LLP, Sheffield, 12 March 2026, no partner named._
- `supported` (verifier=`entailment`, markers=`[13]`, comps=`['c1']`): The FY2026 governance disclosures state that the Audit Committee reviewed the external auditor’s independence and recommended reappointment, but they do not identify the engagement partner. [13] — _reason: Evidence states independence review, reappointment recommendation, and no engagement partner named._
- `supported` (verifier=`entailment`, markers=`[1, 13, 21]`, comps=`['c1']`): The provided documents do not contain the name of the engagement partner responsible for signing Kestrelvale’s FY2026 audit opinion. [1] [13] [21] — _reason: None of the cited excerpts name an engagement partner._

### Q22 (unanswerable · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `90370.6` (server `90353`) | ret `2696.53` | gen `65000.86` | ver `9081.0`
- **Tokens & Cost:** gen `13609/697` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `3944/145` (`$0.0` `known_free_tier`) | ledger delta `21747`

**Submitted Prompt:**
```text
How many people were employed at the Leeds distribution centre at 31 December 2026?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not stated in sources

- FY2026 Annual Report (FY2026_Annual_Report.pdf, page 4-6, “People”): “Closing headcount was 1,254 (2025: 1,238).” [2] It also states: “Average headcount for the nine months to September 2026 was 1,248.” [2] These are group figures (closing vs. nine-month average) and do not give a Leeds distribution centre figure. [2]
- FY2026 Annual Report (FY2026_Annual_Report.pdf, page 4-6, “Distribution”): “The Leeds distribution centre handled 45,600 order lines, up 10.7%.” [2] No Leeds headcount is stated. [2]
- FY2025 Annual Report (FY2025_Annual_Report.pdf, page 4-5, “People”): “Average headcount was 1,226 (2024: 1,171) and closing headcount 1,238.” [1] This reports group average and closing headcount, not Leeds distribution centre headcount. [1]
- FY2025 Annual Report (FY2025_Annual_Report.pdf, page 4-5, “Distribution”): “The Leeds distribution centre handled 41,200 order lines in 2025, up 9.4%.” [1] No Leeds headcount is stated. [1]
- FY2025 Annual Report (FY2025_Annual_Report.pdf, page 11-12, “Employees”): “The average number of employees during the year was 1,226.” [30] This conflicts in measure with the 2025 closing headcount of 1,238 (average vs. closing), but neither is a Leeds distribution centre figure. [1] [30]
- FY2025 Annual Report (FY2025_Annual_Report.pdf, page 3-4, Chair’s statement): “and our 1,238 colleagues for their commitment during a demanding year” [14], consistent with the 2025 closing headcount but not a Leeds distribution centre figure. [1] [14]
- FY2025 Annual Report (FY2025_Annual_Report.pdf, page 1-3): “The group operates two sites in the United Kingdom: a manufacturing plant and head office at Brightside, Sheffield, and a distribution centre at Leeds.” [28] No site-level headcount is stated. [28]

**Conclusion:** The provided sources do not state how many people were employed at the Leeds distribution centre at 31 December 2026. [1] [2] [14] [28] [30] The other provided sources also do not contain this figure: FY2026 Annual Report excerpts [3] [5] [6] [24] [29], Board Meeting Minutes [4] [20] [25], Supplier Agreement Original 2023 [7] [15], Supplier Agreement Revised 2026 [8] [16], Procurement and Compliance Policy [9] [17], Internal Audit Report 2026 [10] [18], Product Technical Specifications [11] [19], Q3 2026 Business Review [12] [21], and Financial Statements FY2026 workbook [13] [22] [23] [26] [27].
```

**Citations:**
- `[1]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[2]` `FY2026_Annual_Report.pdf` p.4–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.\nDaniel Okafor\nChief E"
- `[3]` `FY2026_Annual_Report.pdf` p.6–8 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "At 31 December 2026 the group had a \u00a340.0m committed facility maturing 31 March 2029, of which \u00a316.0m was undrawn.\nCovenants were tested and met throughout the year, with headroom of 1.4 times on the net debt to EBITDA c"
- `[4]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `KESTRELVALE MANUFACTURING LTD`, verified: `verified`): "## KESTRELVALE MANUFACTURING LTD\nMinutes of the board of directors\nExtracts for the year ended 31 December 2026, circulated to the board on 8 January 2027.\nThese extracts are not verbatim; they record the resolutions pas"
- `[5]` `FY2026_Annual_Report.pdf` p.5–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 5 of 20\nFinancial review\nRevenue increased 5.1% to \u00a3156.2m.\nCost of sales rose 6.6% to \u00a3102.9m, reflecting volume growth, the mix shift toward"
- `[6]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Contracted capital commitments at 31 December 2026 were \u00a34.2m, relating to the third annealing furnace approved by the board in November 2026."
- `[7]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "6. Delivery, risk and title 6.1  Time of delivery is of the essence for all Products. 6.2  Products shall be delivered DAP Leeds (Incoterms 2020) to the Customer's distribution centre at Leeds, or to such other address a"
- `[8]` `Supplier_Agreement_Revised_2026.docx` p.2–3 (section: `7. Delivery, payment and indexation`, verified: `verified`): "## 7. Delivery, payment and indexation\n7.1 Clause 6.2 shall be deleted and replaced with: \u201cProducts shall be delivered DDP Kestrelvale Leeds (Incoterms 2020) to the Customer's distribution centre at Leeds.\u201d\n7.2 Clause 5."
- `[9]` `Procurement_and_Compliance_Policy.pdf` p.2–3 (section: `None`, verified: `partial`): "Page 2 of 8\n4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.\n4."
- `[10]` `Internal_Audit_Report_2026.pdf` p.3–4 (section: `None`, verified: `verified`): "Owner: Tomasz Wieczorek.\nDue: 30 April 2027.\nF-02 \u2014 FY2026 rebate not accrued (Medium) Condition.\nUnder the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced va"
- `[11]` `Product_Technical_Specifications.pdf` p.7–7 (section: `None`, verified: `verified`): "Revision Date Change ECN\nA 14 May 2019 Initial release, KV-440 only ECN-0441\nB 4 March 2024 Added 50 mm flanged model; revised seat material ECN-0912\nC 12 September 2026 Added KV-440X; revised derating table; new section"
- `[12]` `Q3_2026_Business_Review.pptx` p.3–3 (section: `Slide 3`, verified: `verified`): "## Slide 3\nTrading performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\nREVENUE (9M)\n\u00a3116.9m\n+6.1% vs prior year\nGROSS MARGIN\n34.1%\n\u2212104 bps\nOPERATING PROFIT (9M)\n\u00a39.8m\n\u22127.4%\nORDER INTAKE\n\u00a3124.6m\n+8.7%\nORD"
- `[13]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Income Statement`, verified: `verified`): "## Sheet: Income Statement\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated income statement |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| L"
- `[14]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[15]` `Supplier_Agreement_Original_2023.pdf` p.7–8 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Schedule 6 \u2014 Change control\n1  No change to a Specification, a Product, a manufacturing process or a subcontractor may be implemented without a written change request accepted by the Customer.\n2  A change request shall s"
- `[16]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `1. Definitions and interpretation`, verified: `verified`): "## 1. Definitions and interpretation\n1.1 In this Deed, unless the context otherwise requires, words and expressions defined in the Original Agreement have the same meanings when used in this Deed.\n1.2 \u201cEffective Date\u201d me"
- `[17]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "2.1 This policy applies to all employees, contractors and agents who commit the group to expenditure, and to all purchases of goods and services other than:\n\u2022  employment contracts and associated payroll costs;\n\u2022  taxes,"
- `[18]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "The exception register contained four live entries at 30 September 2026.\nThe extract below records the entries relevant to this review.\nEach entry records the clause departed from, the approver and the expiry date.\n| Ref"
- `[19]` `Product_Technical_Specifications.pdf` p.2–2 (section: `None`, verified: `verified`): "Model Nominal bore Connection Pressure class Seal\nKV-440-25 25 mm BSPP female PN25 FKM\nKV-440-32 32 mm BSPP female PN25 FKM\nKV-440-40 40 mm BSPP female PN25 FKM\nKV-440-50 50 mm Flanged EN 1092-1 PN25 FKM\nKV-440X-40 40 mm"
- `[20]` `Board_Meeting_Minutes_2026.docx` p.5–5 (section: `Meeting held 3 December 2026`, verified: `verified`): "8. Any other business. The Chair noted that the Audit Committee would meet on 4 December 2026 to consider the final internal audit report and the external audit plan, and that the board would receive a further report on "
- `[21]` `Q3_2026_Business_Review.pptx` p.4–4 (section: `Slide 4`, verified: `verified`): "## Slide 4\nSegment performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Fluid Handling: \u00a355.6m, +4.9%, margin held by surcharge recovery\n\u2022 Precision Seals: \u00a330.4m, +2.8%, KV-440X launch costs absorbed\n\u2022 "
- `[22]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[23]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Index`, verified: `verified`): "## Sheet: Index\n| Kestrelvale Manufacturing Ltd |  |\n| --- | --- |\n| Consolidated financial statements \u2014 working file |  |\n| Year ended 31 December 2026 |  |\n| Prepared by | Jonathan Peel, Group Financial Controller |\n| "
- `[24]` `FY2026_Annual_Report.pdf` p.1–1 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nAnnual Report and Accounts For the year ended 31 December 2026\nReference Annual Report and Accounts 2026\nCompany number 08841267\nRegistered office"
- `[25]` `Board_Meeting_Minutes_2026.docx` p.4–4 (section: `Meeting held 3 December 2026`, verified: `verified`): "## Meeting held 3 December 2026\nPresent: M.\nEllery (Chair), D.\nOkafor, R.\nThorne, P.\nRaghunathan, G.\nLansdowne.\nIn attendance: H.\nMarsh, T.\nWieczorek (item 2)."
- `[26]` `Financial_Statements_FY2026.xlsx` p.2–3 (section: `Sheet: Segment Analysis`, verified: `partial`): "## Sheet: Segment Analysis\n| Kestrelvale Manufacturing Ltd |  |  |  |  |\n| --- | --- | --- | --- | --- |\n| Operating segments |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |\n| Segment | Revenue FY2026 | "
- `[27]` `Financial_Statements_FY2026.xlsx` p.1–2 (section: `Sheet: Balance Sheet`, verified: `verified`): "## Sheet: Balance Sheet\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated balance sheet |  |  |  |  |  |\n| As at 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Line item | "
- `[28]` `FY2025_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 12 March 2026\nThis document contains forward-looking statements.\nActual outcomes may differ material"
- `[29]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[30]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c1']`): - FY2026 Annual Report (FY2026_Annual_Report.pdf, page 4-6, “People”): “Closing headcount was 1,254 (2025: 1,238).” [2] It also states: “Average headcount for the nine months to September 2026 was 1,248.” [2] These are group figures (closing vs. nine-month average) and do not give a Leeds distribution centre figure. [2] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c1']`): - FY2026 Annual Report (FY2026_Annual_Report.pdf, page 4-6, “Distribution”): “The Leeds distribution centre handled 45,600 order lines, up 10.7%.” [2] No Leeds headcount is stated. [2] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): - FY2025 Annual Report (FY2025_Annual_Report.pdf, page 4-5, “People”): “Average headcount was 1,226 (2024: 1,171) and closing headcount 1,238.” [1] This reports group average and closing headcount, not Leeds distribution centre headcount. [1] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): - FY2025 Annual Report (FY2025_Annual_Report.pdf, page 4-5, “Distribution”): “The Leeds distribution centre handled 41,200 order lines in 2025, up 9.4%.” [1] No Leeds headcount is stated. [1] — _reason: _
- `supported` (verifier=`entailment`, markers=`[30, 1]`, comps=`['c1']`): - FY2025 Annual Report (FY2025_Annual_Report.pdf, page 11-12, “Employees”): “The average number of employees during the year was 1,226.” [30] This conflicts in measure with the 2025 closing headcount of 1,238 (average vs. closing), but neither is a Leeds distribution centre figure. [1] [30] — _reason: Evidence states average 1,226 and closing 1,238; no Leeds figure._
- `supported` (verifier=`entailment`, markers=`[14, 1]`, comps=`['c1']`): - FY2025 Annual Report (FY2025_Annual_Report.pdf, page 3-4, Chair’s statement): “and our 1,238 colleagues for their commitment during a demanding year” [14], consistent with the 2025 closing headcount but not a Leeds distribution centre figure. [1] [14] — _reason: Quote and closing headcount 1,238 match; no Leeds headcount given._
- `unsupported` (verifier=`lexical`, markers=`[28]`, comps=`['c1']`): - FY2025 Annual Report (FY2025_Annual_Report.pdf, page 1-3): “The group operates two sites in the United Kingdom: a manufacturing plant and head office at Brightside, Sheffield, and a distribution centre at Leeds.” [28] No site-level headcount is stated. [28] — _reason: _
- `supported` (verifier=`entailment`, markers=`[1, 2, 14, 28, 30]`, comps=`['c1']`): **Conclusion:** The provided sources do not state how many people were employed at the Leeds distribution centre at 31 December 2026. [1] [2] [14] [28] [30] — _reason: Cited sources contain no Leeds distribution centre headcount at 31 Dec 2026._
- `supported` (verifier=`entailment`, markers=`[3, 5, 6, 24, 29, 4, 20, 25, 7, 15, 8, 16, 9, 17, 10, 18, 11, 19, 12, 21, 13, 22, 23, 26, 27]`, comps=`['c1']`): The other provided sources also do not contain this figure: FY2026 Annual Report excerpts [3] [5] [6] [24] [29], Board Meeting Minutes [4] [20] [25], Supplier Agreement Original 2023 [7] [15], Supplier Agreement Revised 2026 [8] [16], Procurement and Compliance Policy [9] [17], Internal Audit Report 2026 [10] [18], Product Technical Specifications [11] [19], Q3 2026 Business Review [12] [21], and Financial Statements FY2026 workbook [13] [22] [23] [26] [27]. — _reason: Listed sources show no Leeds distribution centre employment figure for 31 Dec 2026._

### Q23 (unanswerable · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `87343.86` (server `87328`) | ret `2830.59` | gen `44302.88` | ver `14240.0`
- **Tokens & Cost:** gen `11599/427` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2889/117` (`$0.0` `known_free_tier`) | ledger delta `18181`

**Submitted Prompt:**
```text
What interest margin over SONIA does the revolving credit facility carry?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not stated in sources

- FY2026 Annual Report states: “Borrowings comprise £24.0m drawn under the £40.0m revolving credit facility with Northbank Commercial plc, maturing 31 March 2029. Interest is charged at a margin over SONIA.” The margin amount is not stated. [1]
- FY2025 Annual Report states: “Borrowings comprise amounts drawn under a £40.0m revolving credit facility with Northbank Commercial plc, maturing 31 March 2029. The facility was refinanced on 18 March 2025. Interest is payable at a margin over SONIA, with a commitment fee on the undrawn balance.” The margin amount is not stated. [3]
- FY2025 Annual Report describes the same £40.0m Northbank revolving credit facility (maturing 31 March 2029; £10.0m undrawn at 31 December 2025) and related refinancing/finance costs, but does not state the SONIA margin. [2] [4] [5]
- Q3 2026 Business Review states: “£40.0m revolving facility maturing 31 March 2029; £16.0m undrawn” but does not state the SONIA margin. [6]
- FY2026 Annual Report going concern/viability discussion refers to the £16.0m undrawn element of the facility but does not state the SONIA margin. [14]

The provided sources do not state the interest margin over SONIA for the revolving credit facility. [1] [2] [3] [4] [5] [6] [14] The other provided sources do not state this margin. [7] [8] [9] [10] [11] [12] [13] [15] [16] [17] [18] [19] [20] [21] [22] [23] [24] [25] [26] [27] [28] [29] [30]
```

**Citations:**
- `[1]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Borrowings comprise \u00a324.0m drawn under the \u00a340.0m revolving credit facility with Northbank Commercial plc, maturing 31 March 2029.\nInterest is charged at a margin over SONIA."
- `[2]` `FY2025_Annual_Report.pdf` p.6–7 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Rest of world 15,480 15,000 +3.2%\nTotal revenue 148,610 139,820 +6.3%\nNo single customer represented more than 10% of revenue in either year.\nThe ten largest customers accounted for 34% of revenue (2024: 36%).\nCash flow "
- `[3]` `FY2025_Annual_Report.pdf` p.19–19 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Borrowings comprise amounts drawn under a \u00a340.0m revolving credit facility with Northbank Commercial plc, maturing 31 March 2029.\nThe facility was refinanced on 18 March 2025.\nInterest is payable at a margin over SONIA, "
- `[4]` `FY2025_Annual_Report.pdf` p.9–11 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The external procurement review identified gaps in contract record-keeping and in the consistency of approval evidence for single-source awards.\nA remediation programme is underway and is expected to complete by the thir"
- `[5]` `FY2025_Annual_Report.pdf` p.5–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "People\nAverage headcount was 1,226 (2024: 1,171) and closing headcount 1,238.\nVoluntary attrition was 11.2%.\nThe group recognised three trade unions at Sheffield and concluded a two-year pay agreement in July 2025 provid"
- `[6]` `Q3_2026_Business_Review.pptx` p.10–10 (section: `Slide 10`, verified: `verified`): "## Slide 10\nCapital and liquidity\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 \u00a340.0m revolving facility maturing 31 March 2029; \u00a316.0m undrawn\n\u2022 Covenant headroom 1.4x at 30 September\n\u2022 Capex 9M \u00a36.4m, full"
- `[7]` `Supplier_Agreement_Original_2023.pdf` p.6–7 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "The quality target is not more than 250 defective parts per million.\n3  The Supplier shall submit a corrective action plan within ten Business Days of a written request following any month in which either target is misse"
- `[8]` `Supplier_Agreement_Revised_2026.docx` p.1–2 (section: `3. Reduction in Charges`, verified: `verified`): "## 3. Reduction in Charges\n3.1 With effect from the Price Reduction Date, the Charges set out in Schedule 2 to the Original Agreement shall be reduced by 4.0 per cent.\nThe reduced Charges are set out in Annex 2 to this D"
- `[9]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "1.1 This policy sets out the minimum standards that apply to the purchase of goods and services by Kestrelvale Manufacturing Ltd and its subsidiaries.\nIt exists to ensure that the group obtains value for money, manages s"
- `[10]` `Internal_Audit_Report_2026.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nInternal Audit Report Procurement and supplier payments \u00b7 Period 1 January to 30 September 2026\n| Reference | Internal Audit Report \u2014 Procurement and Supplier Payments |\n| --- | --- |\n| Repo"
- `[11]` `Product_Technical_Specifications.pdf` p.7–8 (section: `None`, verified: `verified`): "Appendix B \u2014 Declaration of conformity (extract)\nThe declaration supplied with each valve states: the manufacturer (Kestrelvale Manufacturing Ltd, Sheffield); the product description and model; the directive applied (201"
- `[12]` `Board_Meeting_Minutes_2026.docx` p.4–4 (section: `Meeting held 21 October 2026`, verified: `verified`): "1. Q3 trading. The Chief Executive presented the results for the nine months to September. Revenue was \u00a3116.9m against \u00a3111.2m in the prior year. Gross margin had fallen to 34.1% and operating profit to \u00a39.8m. The board "
- `[13]` `Financial_Statements_FY2026.xlsx` p.2–3 (section: `Sheet: Segment Analysis`, verified: `partial`): "## Sheet: Segment Analysis\n| Kestrelvale Manufacturing Ltd |  |  |  |  |\n| --- | --- | --- | --- | --- |\n| Operating segments |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |\n| Segment | Revenue FY2026 | "
- `[14]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[15]` `Supplier_Agreement_Original_2023.pdf` p.4–4 (section: `None`, verified: `verified`): "13. Force majeure 13.1  Neither party is liable for failure to perform caused by an event beyond its reasonable control, provided it notifies the other within five Business Days and uses reasonable endeavours to mitigate"
- `[16]` `Supplier_Agreement_Revised_2026.docx` p.3–3 (section: `8. Compliance audit rights`, verified: `verified`): "## 8. Compliance audit rights\n8.1 A new clause 14.5 shall be inserted as follows:\n\u201c14.5 The Supplier shall permit the Customer, on not less than 30 days' written notice and not more than once in any twelve-month period, "
- `[17]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "6.1 All contracts must be in writing and must include the group's standard terms on payment, termination, audit, anti-bribery, confidentiality, data protection and governing law, or an approved deviation recorded under c"
- `[18]` `Internal_Audit_Report_2026.pdf` p.4–5 (section: `None`, verified: `verified`): "The revised cap of \u00a3750,000 is compliant.\nA review of the remaining critical-component contracts will be completed by 31 March 2027.\nOwner: Tomasz Wieczorek.\nDue: 31 March 2027.\nInternal Audit Report \u2014 Procurement and Su"
- `[19]` `Product_Technical_Specifications.pdf` p.6–6 (section: `None`, verified: `verified`): "16.1 The ordering code is constructed as model, nominal bore, connection type, seal option and accessory suffix.\nFor example, KV-440X-40-BSP-FFKM-PA denotes a 40 mm KV-440X with BSPP ports, FFKM seals and a pneumatic act"
- `[20]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `KESTRELVALE MANUFACTURING LTD`, verified: `verified`): "## KESTRELVALE MANUFACTURING LTD\nMinutes of the board of directors\nExtracts for the year ended 31 December 2026, circulated to the board on 8 January 2027.\nThese extracts are not verbatim; they record the resolutions pas"
- `[21]` `Q3_2026_Business_Review.pptx` p.4–4 (section: `Slide 4`, verified: `verified`): "## Slide 4\nSegment performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Fluid Handling: \u00a355.6m, +4.9%, margin held by surcharge recovery\n\u2022 Precision Seals: \u00a330.4m, +2.8%, KV-440X launch costs absorbed\n\u2022 "
- `[22]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Index`, verified: `verified`): "## Sheet: Index\n| Kestrelvale Manufacturing Ltd |  |\n| --- | --- |\n| Consolidated financial statements \u2014 working file |  |\n| Year ended 31 December 2026 |  |\n| Prepared by | Jonathan Peel, Group Financial Controller |\n| "
- `[23]` `Product_Technical_Specifications.pdf` p.6–7 (section: `None`, verified: `verified`): "Symptom Likely cause Action\nLeakage at the seat in the first month Debris trapped during installation Flush, strip and inspect the seat\nKV-440 and KV-440X Valve Series \u2014 Technical Specification Kestrelvale Manufacturing "
- `[24]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "extension of the term from 28 February 2028 to 28 February 2031;\na price reduction of 4.5% effective from 1 July 2026;\nreplacement of the flat 0.5% rebate with tiered rebates of 1.0% to 2.0% above \u00a315.0m;\nan increase in "
- `[25]` `Supplier_Agreement_Revised_2026.docx` p.2–2 (section: `6. Termination`, verified: `verified`): "## 6. Termination\n6.1 Clause 12.3 of the Original Agreement shall be deleted and replaced with the following:\n\u201c12.3 Either party may terminate this Agreement for convenience by giving not less than 180 days' written noti"
- `[26]` `Supplier_Agreement_Original_2023.pdf` p.5–5 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "19. Governing law and disputes 19.1  This Agreement and any dispute arising out of or in connection with it are governed by the laws of England and Wales. 19.2  The parties submit to the exclusive jurisdiction of the cou"
- `[27]` `Product_Technical_Specifications.pdf` p.3–4 (section: `None`, verified: `verified`): "7.1 The table below states the flow coefficient (Cv) at the nominal bore.\nValues are measured at 20 \u00b0C with water and are stated for the fully open position.\nFlow coefficient by nominal bore\nNominal bore KV-440 Cv KV-440"
- `[28]` `Procurement_and_Compliance_Policy.pdf` p.7–8 (section: `None`, verified: `verified`): "Where this summary differs from the operative clause, the operative clause prevails.\nAppendix D \u2014 Delegation of authority\nThe following limits apply to the approval of expenditure and contracts.\nA person may not approve "
- `[29]` `Procurement_and_Compliance_Policy.pdf` p.5–5 (section: `None`, verified: `verified`): "Procurement and Compliance Policy Kestrelvale Manufacturing Ltd \u00b7 08841267\n9.1 Every contract must be reviewed at least once every 24 months to confirm that it remains compliant with this policy, that the commercial term"
- `[30]` `Q3_2026_Business_Review.pptx` p.7–7 (section: `Slide 7`, verified: `verified`): "## Slide 7\nDelivery and quality\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 On-time delivery 94.2% in Q3 (target 96%, contractual floor 95%)\n\u2022 Customer defects 310 PPM in Q3 (target \u2264 250)\n\u2022 Two expedited a"

**Claim Verification:**
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - FY2026 Annual Report states: “Borrowings comprise £24.0m drawn under the £40.0m revolving credit facility with Northbank Commercial plc, maturing 31 March 2029. — _reason: _
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): Interest is charged at a margin over SONIA.” The margin amount is not stated. [1] — _reason: Evidence states margin over SONIA; amount not stated._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - FY2025 Annual Report states: “Borrowings comprise amounts drawn under a £40.0m revolving credit facility with Northbank Commercial plc, maturing 31 March 2029. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): The facility was refinanced on 18 March 2025. — _reason: _
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): Interest is payable at a margin over SONIA, with a commitment fee on the undrawn balance.” The margin amount is not stated. [3] — _reason: Evidence matches terms and does not state margin amount._
- `unsupported` (verifier=`lexical`, markers=`[2, 4, 5]`, comps=`['c1']`): - FY2025 Annual Report describes the same £40.0m Northbank revolving credit facility (maturing 31 March 2029; £10.0m undrawn at 31 December 2025) and related refinancing/finance costs, but does not state the SONIA margin. [2] [4] [5] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[6]`, comps=`['c1']`): - Q3 2026 Business Review states: “£40.0m revolving facility maturing 31 March 2029; £16.0m undrawn” but does not state the SONIA margin. [6] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[14]`, comps=`['c1']`): - FY2026 Annual Report going concern/viability discussion refers to the £16.0m undrawn element of the facility but does not state the SONIA margin. [14] — _reason: _
- `supported` (verifier=`entailment`, markers=`[1, 2, 3, 4, 5, 6, 14]`, comps=`['c1']`): The provided sources do not state the interest margin over SONIA for the revolving credit facility. [1] [2] [3] [4] [5] [6] [14] — _reason: Cited sources mention margin over SONIA but no amount._
- `supported` (verifier=`entailment`, markers=`[7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30]`, comps=`['c1']`): The other provided sources do not state this margin. [7] [8] [9] [10] [11] [12] [13] [15] [16] [17] [18] [19] [20] [21] [22] [23] [24] [25] [26] [27] [28] [29] [30] — _reason: None of the cited sources state the interest margin._

### Q24 (unanswerable · hard)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `71069.23` (server `71055`) | ret `2609.88` | gen `38971.11` | ver `10868.0`
- **Tokens & Cost:** gen `12733/600` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `5117/225` (`$0.0` `known_free_tier`) | ledger delta `21319`

**Submitted Prompt:**
```text
What average price per tonne did Kestrelvale pay Aalton Steel Group in FY2026?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not stated in sources

- Financial_Statements_FY2026.xlsx (Sheet: Supplier Spend, page 3): Aalton Steel Group FY2026 spend is shown as £21,360 (£000), with no tonnage/quantity: “Aalton Steel Group | Stainless bar and plate | 21360 |  | 60 days | 07 Nov 2025” and “Year ended 31 December 2026 · £000”. [1] No average price per tonne can be calculated from this spend figure alone. [1]
- Q3_2026_Business_Review.pptx (Slide 6, page 6): a nine-month figure is reported: “• Total supplier spend £104.2m for the nine months” and “• Aalton Steel: £21.4m, 20.5% of spend”. [11] This conflicts in period/scope with the FY2026 year-end spend in [1] (nine months vs. year ended 31 December 2026) and provides no tonnage. [1] [11]
- Internal_Audit_Report_2026.pdf (page 8): Aalton purchase orders are listed without tonnage: “PO-2026-0455 | Aalton Steel Group | 312,800 | 03 Jun 2026 | 09 Jun 2026 | None” and “PO-2026-1102 | Aalton Steel Group | 241,600 | 18 Sep 2026 | 24 Sep 2026 | None”. [4] The contract register extract also shows value but no tonnage: “KML-AS-2022-04 | Aalton Steel Group | 21,360 | 07 Nov 2025 | Compliant”. [21]
- FY2025_Annual_Report.pdf (page 9): a stainless-steel price sensitivity is given, but not Aalton tonnes or an FY2026 price per tonne: “A 10% movement in stainless steel prices would affect annual cost of sales by approximately £2.6m before mitigation.” [30]

The provided sources do not state the tonnes purchased from Aalton Steel Group in FY2026 or the average price per tonne paid, so the requested average price per tonne cannot be determined from the sources. [1] [4] [11] [21] [30]

Other provided sources do not contain Aalton FY2026 tonnage or price-per-tonne information: [2] [3] [5] [6] [7] [8] [9] [10] [12] [13] [14] [15] [16] [17] [18] [19] [20] [22] [23] [24] [25] [26] [27] [28] [29]
```

**Citations:**
- `[1]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[2]` `FY2025_Annual_Report.pdf` p.5–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "People\nAverage headcount was 1,226 (2024: 1,171) and closing headcount 1,238.\nVoluntary attrition was 11.2%.\nThe group recognised three trade unions at Sheffield and concluded a two-year pay agreement in July 2025 provid"
- `[3]` `FY2026_Annual_Report.pdf` p.11–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nDividends\nAn interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (\u00a31,240,000).\nThe directors"
- `[4]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "| PO number | Supplier | Value (\u00a3) | PO date | Invoice date | Exception |\n| --- | --- | --- | --- | --- | --- |\n| PO-2026-0408 | Tarnwell Polymers Ltd | 184,200 | 12 May 2026 | 18 May 2026 | None |\n| PO-2026-0412 | Tarnw"
- `[5]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "3.1 \u201cContract\u201d means any agreement, purchase order or standing arrangement under which the group becomes liable to pay a supplier, including renewals and extensions.\n3.2 \u201cCritical component\u201d means a component listed in A"
- `[6]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[7]` `Supplier_Agreement_Original_2023.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nFramework Supply Agreement Dated 1 March 2023\n| Reference | Framework Supply Agreement \u2014 Tarnwell Polymers Ltd |\n| --- | --- |\n| Supplier | Tarnwell Polymers Ltd |\n| Supplier number | SUP-00"
- `[8]` `Supplier_Agreement_Revised_2026.docx` p.1–2 (section: `3. Reduction in Charges`, verified: `verified`): "## 3. Reduction in Charges\n3.1 With effect from the Price Reduction Date, the Charges set out in Schedule 2 to the Original Agreement shall be reduced by 4.0 per cent.\nThe reduced Charges are set out in Annex 2 to this D"
- `[9]` `Product_Technical_Specifications.pdf` p.3–4 (section: `None`, verified: `verified`): "7.1 The table below states the flow coefficient (Cv) at the nominal bore.\nValues are measured at 20 \u00b0C with water and are stated for the fully open position.\nFlow coefficient by nominal bore\nNominal bore KV-440 Cv KV-440"
- `[10]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "extension of the term from 28 February 2028 to 28 February 2031;\na price reduction of 4.5% effective from 1 July 2026;\nreplacement of the flat 0.5% rebate with tiered rebates of 1.0% to 2.0% above \u00a315.0m;\nan increase in "
- `[11]` `Q3_2026_Business_Review.pptx` p.6–6 (section: `Slide 6`, verified: `verified`): "## Slide 6\nSupplier spend\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Total supplier spend \u00a3104.2m for the nine months\n\u2022 Tarnwell Polymers: \u00a317.9m, 17.2% of spend\n\u2022 Aalton Steel: \u00a321.4m, 20.5% of spend\n\u2022 Sp"
- `[12]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[13]` `Supplier_Agreement_Original_2023.pdf` p.4–4 (section: `None`, verified: `verified`): "13. Force majeure 13.1  Neither party is liable for failure to perform caused by an event beyond its reasonable control, provided it notifies the other within five Business Days and uses reasonable endeavours to mitigate"
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.2–2 (section: `6. Termination`, verified: `verified`): "## 6. Termination\n6.1 Clause 12.3 of the Original Agreement shall be deleted and replaced with the following:\n\u201c12.3 Either party may terminate this Agreement for convenience by giving not less than 180 days' written noti"
- `[15]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "1.1 This policy sets out the minimum standards that apply to the purchase of goods and services by Kestrelvale Manufacturing Ltd and its subsidiaries.\nIt exists to ensure that the group obtains value for money, manages s"
- `[16]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[17]` `Product_Technical_Specifications.pdf` p.7–8 (section: `None`, verified: `verified`): "Appendix B \u2014 Declaration of conformity (extract)\nThe declaration supplied with each valve states: the manufacturer (Kestrelvale Manufacturing Ltd, Sheffield); the product description and model; the directive applied (201"
- `[18]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `KESTRELVALE MANUFACTURING LTD`, verified: `verified`): "## KESTRELVALE MANUFACTURING LTD\nMinutes of the board of directors\nExtracts for the year ended 31 December 2026, circulated to the board on 8 January 2027.\nThese extracts are not verbatim; they record the resolutions pas"
- `[19]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[20]` `Financial_Statements_FY2026.xlsx` p.2–3 (section: `Sheet: Segment Analysis`, verified: `partial`): "## Sheet: Segment Analysis\n| Kestrelvale Manufacturing Ltd |  |  |  |  |\n| --- | --- | --- | --- | --- |\n| Operating segments |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |\n| Segment | Revenue FY2026 | "
- `[21]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "Twelve of the 42 records in the contract register were tested.\nThe table records the condition found against each record.\n\u201cReview overdue\u201d means that no review was recorded within the 24-month cycle required by clause 9."
- `[22]` `FY2026_Annual_Report.pdf` p.4–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.\nDaniel Okafor\nChief E"
- `[23]` `Supplier_Agreement_Revised_2026.docx` p.5–5 (section: `Annex 2 — Illustration of the price adjustment`, verified: `verified`): "## Annex 2 \u2014 Illustration of the price adjustment\nThe following table illustrates the effect of clause 3.1 on the principal Products.\nFigures are per unit in pounds sterling and are provided for illustration only; the Ch"
- `[24]` `Internal_Audit_Report_2026.pdf` p.4–4 (section: `None`, verified: `verified`): "Criteria.\nClause 8.2 of PRO-PR-004 requires a purchase order to be raised before the supplier's invoice is received, and prohibits payment where there is no matching purchase order.\nCause.\nTwo of the three orders related"
- `[25]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[26]` `Supplier_Agreement_Original_2023.pdf` p.7–8 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Schedule 6 \u2014 Change control\n1  No change to a Specification, a Product, a manufacturing process or a subcontractor may be implemented without a written change request accepted by the Customer.\n2  A change request shall s"
- `[27]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[28]` `Internal_Audit_Report_2026.pdf` p.2–2 (section: `None`, verified: `verified`): "This review assessed the design and operating effectiveness of controls over procurement and supplier payments for the period 1 January to 30 September 2026.\nThe review covered the Sheffield and Leeds sites and the group"
- `[29]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 16 July 2026`, verified: `verified`): "## Meeting held 16 July 2026\nPresent: M.\nEllery (Chair), D.\nOkafor, R.\nThorne, P.\nRaghunathan, G.\nLansdowne.\nIn attendance: H.\nMarsh, J.\nPeel (Group Financial Controller, item 2)."
- `[30]` `FY2025_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Stainless steel and fluoroelastomer prices are cyclical.\nWhere contracts permit, the group passes increases through surcharge mechanisms; where they do not, margin is exposed.\nA 10% movement in stainless steel prices wou"

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): - Financial_Statements_FY2026.xlsx (Sheet: Supplier Spend, page 3): Aalton Steel Group FY2026 spend is shown as £21,360 (£000), with no tonnage/quantity: “Aalton Steel Group | Stainless bar and plate | 21360 |  | 60 days | 07 Nov 2025” and “Year ended 31 December 2026 · £000”. [1] — _reason: _
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): No average price per tonne can be calculated from this spend figure alone. [1] — _reason: Spend shown but no tonnage; price per tonne not calculable._
- `supported` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): - Q3_2026_Business_Review.pptx (Slide 6, page 6): a nine-month figure is reported: “• Total supplier spend £104.2m for the nine months” and “• Aalton Steel: £21.4m, 20.5% of spend”. [11] — _reason: Slide 6 contains both quoted nine-month spend figures._
- `supported` (verifier=`entailment`, markers=`[1, 11]`, comps=`['c1']`): This conflicts in period/scope with the FY2026 year-end spend in [1] (nine months vs. year ended 31 December 2026) and provides no tonnage. [1] [11] — _reason: Evidence shows nine-month vs year-end periods and no tonnage._
- `supported` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): - Internal_Audit_Report_2026.pdf (page 8): Aalton purchase orders are listed without tonnage: “PO-2026-0455 | Aalton Steel Group | 312,800 | 03 Jun 2026 | 09 Jun 2026 | None” and “PO-2026-1102 | Aalton Steel Group | 241,600 | 18 Sep 2026 | 24 Sep 2026 | None”. [4] — _reason: Both Aalton PO rows match and include no tonnage._
- `supported` (verifier=`entailment`, markers=`[21]`, comps=`['c1']`): The contract register extract also shows value but no tonnage: “KML-AS-2022-04 | Aalton Steel Group | 21,360 | 07 Nov 2025 | Compliant”. [21] — _reason: Contract register row matches and shows no tonnage._
- `unsupported` (verifier=`lexical`, markers=`[30]`, comps=`['c1']`): - FY2025_Annual_Report.pdf (page 9): a stainless-steel price sensitivity is given, but not Aalton tonnes or an FY2026 price per tonne: “A 10% movement in stainless steel prices would affect annual cost of sales by approximately £2.6m before mitigation.” [30] — _reason: _
- `supported` (verifier=`entailment`, markers=`[1, 4, 11, 21, 30]`, comps=`['c1']`): The provided sources do not state the tonnes purchased from Aalton Steel Group in FY2026 or the average price per tonne paid, so the requested average price per tonne cannot be determined from the sources. [1] [4] [11] [21] [30] — _reason: Cited sources show values only, no Aalton tonnes or price/tonne._
- `supported` (verifier=`entailment`, markers=`[2, 3, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 27, 28, 29]`, comps=`['c1']`): Other provided sources do not contain Aalton FY2026 tonnage or price-per-tonne information: [2] [3] [5] [6] [7] [8] [9] [10] [12] [13] [14] [15] [16] [17] [18] [19] [20] [22] [23] [24] [25] [26] [27] [28] [29] — _reason: Provided excerpts contain no Aalton FY2026 tonnage or price-per-tonne._

### Q25 (unanswerable · hard)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `87851.49` (server `87837`) | ret `2854.1` | gen `50866.94` | ver `20010.0`
- **Tokens & Cost:** gen `11619/678` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `3637/0` (`$0.0` `known_free_tier`) | ledger delta `18357`

**Submitted Prompt:**
```text
How much of the £96,300 Sheffield stock variance had been recovered as at 31 December 2026?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not stated in sources

- Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 5-6, F-08): “The cycle count programme at Sheffield identified a net variance of £96,300 in the nine months to 30 September 2026, of which £61,400 related to FFKM seal components.” [1] It states: “The investigation is ongoing at the date of this report and the recoverable amount has not been determined.” [1] Management response: “Accepted. Investigation ongoing; a stock transfer control was implemented in October 2026.” [1]
- Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 7): F-08 is listed as “Stock count variance at Sheffield | Chief Financial Officer | 31 January 2027 | Yes,” with no recovered amount shown. [5] The follow-up table states: “IA-2024-07 | Stock count variance above tolerance | Closed 2025 | Reopened — recurred (F-08).” [30]
- Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 2): summary lists “F-08 | Repeat: stock count variance at Sheffield | High | Accepted.” [29]
- Q3 2026 Business Review (Q3_2026_Business_Review.pptx, slide 9, page 9; dated 22 October 2026 on slide 1): “F-08 | Stock variance | Investigation ongoing.” [11] [19]
- Board Meeting Minutes (Board_Meeting_Minutes_2026.docx, 10 September 2026, page 3): “The board noted the two high findings (F-01 and F-04) and the repeat finding on stock variance (F-08). The board asked that remediation be tracked monthly and reported to the Audit Committee.” [24] No recovered amount is stated. [24]
- FY2026 Annual Report (FY2026_Annual_Report.pdf, page 4-6): “Stock accuracy was 98.6%.” [27] No amount recovered from the £96,300 Sheffield variance is stated. [27]
- FY2025 Annual Report (FY2025_Annual_Report.pdf, page 4-5): “Stock accuracy measured by cycle count was 98.1%.” [3] This does not report recovery of the FY2026 £96,300 Sheffield variance. [3]

**Conclusion:** The provided sources do not state how much of the £96,300 Sheffield stock variance had been recovered as at 31 December 2026; the available documents report the investigation as ongoing and the recoverable amount as not determined at the report/review dates shown. [1] [5] [11] [19] [24] [27] [29] [30] No recovery amount is stated in the other provided sources. [2] [4] [6] [7] [8] [9] [10] [12] [13] [14] [15] [16] [17] [18] [20] [21] [22] [23] [25] [26] [28]
```

**Citations:**
- `[1]` `Internal_Audit_Report_2026.pdf` p.5–6 (section: `None`, verified: `verified`): "Seven of 42 records in the contract register had no review date, and five of those had no signed contract attached.\nCriteria.\nClauses 9.1 to 9.3 of PRO-PR-004.\nEffect.\nThe group cannot demonstrate that those contracts re"
- `[2]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[3]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[4]` `Board_Meeting_Minutes_2026.docx` p.4–4 (section: `Meeting held 3 December 2026`, verified: `verified`): "## Meeting held 3 December 2026\nPresent: M.\nEllery (Chair), D.\nOkafor, R.\nThorne, P.\nRaghunathan, G.\nLansdowne.\nIn attendance: H.\nMarsh, T.\nWieczorek (item 2)."
- `[5]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "| Ref | Owner | Due date | Accepted |\n| --- | --- | --- | --- |\n| F-01 | Head of Procurement | 30 April 2027 | Yes |\n| F-02 | Group Financial Controller | 31 December 2026 | Yes |\n| F-03 | Group Financial Controller | 31"
- `[6]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Contracted capital commitments at 31 December 2026 were \u00a34.2m, relating to the third annealing furnace approved by the board in November 2026."
- `[7]` `Supplier_Agreement_Original_2023.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nFramework Supply Agreement Dated 1 March 2023\n| Reference | Framework Supply Agreement \u2014 Tarnwell Polymers Ltd |\n| --- | --- |\n| Supplier | Tarnwell Polymers Ltd |\n| Supplier number | SUP-00"
- `[8]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `Parties`, verified: `verified`): "## Parties\n(1) KESTRELVALE MANUFACTURING LTD, a company incorporated in England and Wales (company number 08841267) whose registered office is at Unit 7, Brightside Industrial Estate, Sheffield S9 2LR (the \u201cCustomer\u201d); a"
- `[9]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[10]` `Product_Technical_Specifications.pdf` p.1–1 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nTechnical Specification KV-440 / KV-440X \u00b7 Document TS-440 \u00b7 Rev C \u00b7 12 September 2026\nReference KV-440 and KV-440X Valve Series \u2014 Technical Specification\nApplies to KV-440 and KV-440X valve"
- `[11]` `Q3_2026_Business_Review.pptx` p.9–9 (section: `Slide 9`, verified: `verified`): "## Slide 9\nInternal audit remediation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n| Ref | Finding | Status |\n| --- | --- | --- |\n| F-01 | Contract not tendered | Business case due Apr 2027 |\n| F-02 | Rebate a"
- `[12]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[13]` `FY2025_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 12 March 2026\nThis document contains forward-looking statements.\nActual outcomes may differ material"
- `[14]` `Supplier_Agreement_Original_2023.pdf` p.2–2 (section: `None`, verified: `verified`): "4. Supply obligations and forecasts 4.1  The Supplier shall supply the Products in accordance with purchase orders accepted by it and with the Specification. 4.2  The Customer shall provide a rolling twelve-month forecas"
- `[15]` `Supplier_Agreement_Revised_2026.docx` p.6–6 (section: `Execution`, verified: `verified`): "## Execution\nExecuted as a deed on 18 June 2026.\nSigned for and on behalf of KESTRELVALE MANUFACTURING LTD\nName: Rebecca Thorne\nPosition: Chief Financial Officer\nSigned for and on behalf of TARNWELL POLYMERS LTD\nName: Ia"
- `[16]` `Procurement_and_Compliance_Policy.pdf` p.3–3 (section: `None`, verified: `verified`): "5.2 The business case for a single-source award must set out the technical or commercial reason, the alternatives considered, the proposed price benchmark and the duration of the proposed award.\n5.3 Single-source awards "
- `[17]` `Product_Technical_Specifications.pdf` p.7–7 (section: `None`, verified: `verified`): "Revision Date Change ECN\nA 14 May 2019 Initial release, KV-440 only ECN-0441\nB 4 March 2024 Added 50 mm flanged model; revised seat material ECN-0912\nC 12 September 2026 Added KV-440X; revised derating table; new section"
- `[18]` `Board_Meeting_Minutes_2026.docx` p.5–5 (section: `Meeting held 3 December 2026`, verified: `verified`): "These extracts were approved by the Chair on 8 January 2027."
- `[19]` `Q3_2026_Business_Review.pptx` p.1–1 (section: `Slide 1`, verified: `verified`): "## Slide 1\nQ3 2026 Business Review\nKestrelvale Manufacturing Ltd \u00b7 22 October 2026 \u00b7 Board and senior leadership"
- `[20]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Index`, verified: `verified`): "## Sheet: Index\n| Kestrelvale Manufacturing Ltd |  |\n| --- | --- |\n| Consolidated financial statements \u2014 working file |  |\n| Year ended 31 December 2026 |  |\n| Prepared by | Jonathan Peel, Group Financial Controller |\n| "
- `[21]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `KESTRELVALE MANUFACTURING LTD`, verified: `verified`): "## KESTRELVALE MANUFACTURING LTD\nMinutes of the board of directors\nExtracts for the year ended 31 December 2026, circulated to the board on 8 January 2027.\nThese extracts are not verbatim; they record the resolutions pas"
- `[22]` `FY2026_Annual_Report.pdf` p.6–8 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "At 31 December 2026 the group had a \u00a340.0m committed facility maturing 31 March 2029, of which \u00a316.0m was undrawn.\nCovenants were tested and met throughout the year, with headroom of 1.4 times on the net debt to EBITDA c"
- `[23]` `Internal_Audit_Report_2026.pdf` p.3–4 (section: `None`, verified: `verified`): "Owner: Tomasz Wieczorek.\nDue: 30 April 2027.\nF-02 \u2014 FY2026 rebate not accrued (Medium) Condition.\nUnder the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced va"
- `[24]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 10 September 2026`, verified: `verified`): "1. Internal audit interim report. F. Adeyemi presented the interim findings for the period to 30 September 2026. The board noted the two high findings (F-01 and F-04) and the repeat finding on stock variance (F-08). The "
- `[25]` `Financial_Statements_FY2026.xlsx` p.1–2 (section: `Sheet: Balance Sheet`, verified: `verified`): "## Sheet: Balance Sheet\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated balance sheet |  |  |  |  |  |\n| As at 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Line item | "
- `[26]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[27]` `FY2026_Annual_Report.pdf` p.4–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.\nDaniel Okafor\nChief E"
- `[28]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Income Statement`, verified: `verified`): "## Sheet: Income Statement\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated income statement |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| L"
- `[29]` `Internal_Audit_Report_2026.pdf` p.2–2 (section: `None`, verified: `verified`): "This review assessed the design and operating effectiveness of controls over procurement and supplier payments for the period 1 January to 30 September 2026.\nThe review covered the Sheffield and Leeds sites and the group"
- `[30]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "| Prior ref | Finding | Reported status | Audit conclusion |\n| --- | --- | --- | --- |\n| IA-2024-07 | Stock count variance above tolerance | Closed 2025 | Reopened \u2014 recurred (F-08) |\n| IA-2025-02 | Contract register inc"

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): - Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 5-6, F-08): “The cycle count programme at Sheffield identified a net variance of £96,300 in the nine months to 30 September 2026, of which £61,400 related to FFKM seal components.” [1] It states: “The investigation is ongoing at the date of this report and the recoverable amount has not been determined.” [1] Management response: “Accepted. — _reason: _
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): Investigation ongoing; a stock transfer control was implemented in October 2026.” [1] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): - Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 7): F-08 is listed as “Stock count variance at Sheffield | Chief Financial Officer | 31 January 2027 | Yes,” with no recovered amount shown. [5] — _reason: _
- `error` (verifier=`entailment`, markers=`[30]`, comps=`['c1']`): The follow-up table states: “IA-2024-07 | Stock count variance above tolerance | Closed 2025 | Reopened — recurred (F-08).” [30] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[29]`, comps=`['c1']`): - Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 2): summary lists “F-08 | Repeat: stock count variance at Sheffield | High | Accepted.” [29] — _reason: _
- `error` (verifier=`entailment`, markers=`[11, 19]`, comps=`['c1']`): - Q3 2026 Business Review (Q3_2026_Business_Review.pptx, slide 9, page 9; dated 22 October 2026 on slide 1): “F-08 | Stock variance | Investigation ongoing.” [11] [19] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - Board Meeting Minutes (Board_Meeting_Minutes_2026.docx, 10 September 2026, page 3): “The board noted the two high findings (F-01 and F-04) and the repeat finding on stock variance (F-08). — _reason: _
- `error` (verifier=`entailment`, markers=`[24]`, comps=`['c1']`): The board asked that remediation be tracked monthly and reported to the Audit Committee.” [24] No recovered amount is stated. [24] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[27]`, comps=`['c1']`): - FY2026 Annual Report (FY2026_Annual_Report.pdf, page 4-6): “Stock accuracy was 98.6%.” [27] No amount recovered from the £96,300 Sheffield variance is stated. [27] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): - FY2025 Annual Report (FY2025_Annual_Report.pdf, page 4-5): “Stock accuracy measured by cycle count was 98.1%.” [3] This does not report recovery of the FY2026 £96,300 Sheffield variance. [3] — _reason: _
- `error` (verifier=`entailment`, markers=`[1, 5, 11, 19, 24, 27, 29, 30]`, comps=`['c1']`): **Conclusion:** The provided sources do not state how much of the £96,300 Sheffield stock variance had been recovered as at 31 December 2026; the available documents report the investigation as ongoing and the recoverable amount as not determined at the report/review dates shown. [1] [5] [11] [19] [24] [27] [29] [30] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[2, 4, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 23, 25, 26, 28]`, comps=`['c1']`): No recovery amount is stated in the other provided sources. [2] [4] [6] [7] [8] [9] [10] [12] [13] [14] [15] [16] [17] [18] [20] [21] [22] [23] [25] [26] [28] — _reason: verification timed out after 20s_

### Q26 (citation_evidence · easy)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `81052.88` (server `81035`) | ret `6041.63` | gen `37226.52` | ver `7697.0`
- **Tokens & Cost:** gen `8455/522` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `687/63` (`$0.0` `known_free_tier`) | ledger delta `9727`

**Submitted Prompt:**
```text
Quote the exact wording of the liability cap in the revised supplier agreement and state its clause number.

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Revised liability cap £750,000

- **[c1] Exact wording (revised supplier agreement):** The Supplier Agreement Revised 2026 (Supplier_Agreement_Revised_2026.docx, page 2, section 5. Liability) states: “5.1 Clause 11.2 of the Original Agreement shall be deleted and replaced with the following: “11.2 Subject to clause 11.1, the Supplier's total aggregate liability arising under or in connection with this Agreement, whether in contract, tort (including negligence) or otherwise, shall not exceed £750,000 (seven hundred and fifty thousand pounds).”” [2]
- **[c2] Clause number:** The liability cap is clause 11.2, as replaced by clause 5.1 of the variation deed (Supplier_Agreement_Revised_2026.docx, page 2, section 5. Liability). [2]

**Conflicting/related source positions (reported, not resolved):**
- Original agreement (Supplier_Agreement_Original_2023.pdf, page 4, clause 11.2): “11.2  Subject to clause 11.1, the Supplier's total aggregate liability arising under or in connection with this Agreement, whether in contract, tort (including negligence) or otherwise, shall not exceed £250,000 (two hundred and fifty thousand pounds).” [8]
- Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 4, F-04): “The liability cap in the original Tarnwell agreement was £250,000.” and “The variation deed dated 18 June 2026 raises the cap to £750,000 with effect from 1 July 2026.” [3]
- Procurement and Compliance Policy (Procurement_and_Compliance_Policy.pdf, page 4, clause 6.4): “Where a contract relates to a critical component and the supplier's liability cap is below £500,000, the contract must be approved by the Head of Procurement and by Legal before signature.” [5]
- FY2026 Annual Report (FY2026_Annual_Report.pdf, page 9): “The liability cap in the revised Tarnwell agreement is £750,000, which the board considers proportionate to the risk retained.” [4] The Chair’s statement also notes the revised agreement “raises the liability cap…” (FY2026_Annual_Report.pdf, page 1-3). [1]
```

**Citations:**
- `[1]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[2]` `Supplier_Agreement_Revised_2026.docx` p.2–2 (section: `5. Liability`, verified: `verified`): "## 5. Liability\n5.1 Clause 11.2 of the Original Agreement shall be deleted and replaced with the following:\n\u201c11.2 Subject to clause 11.1, the Supplier's total aggregate liability arising under or in connection with this "
- `[3]` `Internal_Audit_Report_2026.pdf` p.4–4 (section: `None`, verified: `verified`): "Criteria.\nClause 8.2 of PRO-PR-004 requires a purchase order to be raised before the supplier's invoice is received, and prohibits payment where there is no matching purchase order.\nCause.\nTwo of the three orders related"
- `[4]` `FY2026_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The group carries product liability insurance of \u00a310m per occurrence (2025: \u00a310m).\nThe liability cap in the revised Tarnwell agreement is \u00a3750,000, which the board considers proportionate to the risk retained."
- `[5]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "6.1 All contracts must be in writing and must include the group's standard terms on payment, termination, audit, anti-bribery, confidentiality, data protection and governing law, or an approved deviation recorded under c"
- `[8]` `Supplier_Agreement_Original_2023.pdf` p.4–4 (section: `None`, verified: `verified`): "11. Liability 11.1  Nothing in this Agreement excludes or limits either party's liability for death or personal injury caused by negligence, fraud or fraudulent misrepresentation, or any other liability that cannot lawfu"

**Claim Verification:**
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - **[c1] Exact wording (revised supplier agreement):** The Supplier Agreement Revised 2026 (Supplier_Agreement_Revised_2026.docx, page 2, section 5. — _reason: _
- `supported` (verifier=`entailment`, markers=`[2]`, comps=`['c1']`): Liability) states: “5.1 Clause 11.2 of the Original Agreement shall be deleted and replaced with the following: “11.2 Subject to clause 11.1, the Supplier's total aggregate liability arising under or in connection with this Agreement, whether in contract, tort (including negligence) or otherwise, shall not exceed £750,000 (seven hundred and fifty thousand pounds).”” [2] — _reason: Quoted clause 5.1 text matches evidence exactly._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): - **[c2] Clause number:** The liability cap is clause 11.2, as replaced by clause 5.1 of the variation deed (Supplier_Agreement_Revised_2026.docx, page 2, section 5. — _reason: _
- `unsupported` (verifier=`entailment`, markers=`[2]`, comps=`['c1']`): Liability). [2] — _reason: Claim is a fragment with no verifiable factual assertion._
- `unsupported` (verifier=`lexical`, markers=`[8]`, comps=`['c1']`): - Original agreement (Supplier_Agreement_Original_2023.pdf, page 4, clause 11.2): “11.2  Subject to clause 11.1, the Supplier's total aggregate liability arising under or in connection with this Agreement, whether in contract, tort (including negligence) or otherwise, shall not exceed £250,000 (two hundred and fifty thousand pounds).” [8] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): - Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 4, F-04): “The liability cap in the original Tarnwell agreement was £250,000.” and “The variation deed dated 18 June 2026 raises the cap to £750,000 with effect from 1 July 2026.” [3] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): - Procurement and Compliance Policy (Procurement_and_Compliance_Policy.pdf, page 4, clause 6.4): “Where a contract relates to a critical component and the supplier's liability cap is below £500,000, the contract must be approved by the Head of Procurement and by Legal before signature.” [5] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[4, 1]`, comps=`['c1']`): - FY2026 Annual Report (FY2026_Annual_Report.pdf, page 9): “The liability cap in the revised Tarnwell agreement is £750,000, which the board considers proportionate to the risk retained.” [4] The Chair’s statement also notes the revised agreement “raises the liability cap…” (FY2026_Annual_Report.pdf, page 1-3). [1] — _reason: _

### Q27 (citation_evidence · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `80355.59` (server `80341`) | ret `21.53` | gen `56120.02` | ver `10739.0`
- **Tokens & Cost:** gen `4814/505` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2073/111` (`$0.0` `known_free_tier`) | ledger delta `10272`

**Submitted Prompt:**
```text
Give the exact cell reference and value for FY2026 operating profit in the financial statements workbook.

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 13,610 (£000); no cell reference

- Financial_Statements_FY2026.xlsx, Sheet: Income Statement (page 1) shows FY2026 operating profit as a formula row with no displayed value: “| Operating profit |  |  |  |  | Formula: gross profit less distribution and administrative costs |”. [3]
- Calculation (Sheet: Income Statement, page 1, £000): 156,240 (Revenue) + (-102,880) (Cost of sales) = 53,360 (Gross profit); 53,360 + (-18,240) (Distribution costs) + (-21,510) (Administrative expenses) = 13,610 (Operating profit, FY2026). [3] Supporting quotes: “| Revenue | 156240 | 148610 | 139820 |  |  |”; “| Cost of sales | -102880 | -96470 | -92310 |  |  |”; “| Distribution costs | -18240 | -17380 | -16110 |  |  |”; “| Administrative expenses | -21510 | -20410 | -19280 |  |  |”. [3]
- Cross-check (Sheet: Segment Analysis, pages 2-3, £000): 8,940 (Fluid Handling) + 6,120 (Precision Seals) + 1,980 (Distribution & Service) + 1,360 (Industrial Coatings) = 18,400; 18,400 + (-4,790) (Central costs) = 13,610, consistent with the Income Statement (no conflict). [1] Supporting quotes: “| Fluid Handling | 74890 | 71240 | 8940 | 9240 |”; “| Precision Seals | 41260 | 39880 | 6120 | 6780 |”; “| Distribution & Service | 26410 | 24600 | 1980 | 1990 |”; “| Industrial Coatings | 13680 | 12890 | 1360 | 1270 |”; “| Central costs | 0 | 0 | -4790 | -4930 |”. [1]
- The provided workbook extracts do not state an exact Excel cell reference for FY2026 operating profit on either sheet; therefore the exact cell reference cannot be given from the sources. [1] [3]
```

**Citations:**
- `[1]` `Financial_Statements_FY2026.xlsx` p.2–3 (section: `Sheet: Segment Analysis`, verified: `partial`): "## Sheet: Segment Analysis\n| Kestrelvale Manufacturing Ltd |  |  |  |  |\n| --- | --- | --- | --- | --- |\n| Operating segments |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |\n| Segment | Revenue FY2026 | "
- `[3]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Income Statement`, verified: `verified`): "## Sheet: Income Statement\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated income statement |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| L"

**Claim Verification:**
- `partial` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): - Financial_Statements_FY2026.xlsx, Sheet: Income Statement (page 1) shows FY2026 operating profit as a formula row with no displayed value: “| Operating profit |  |  |  |  | Formula: gross profit less distribution and administrative costs |”. [3] — _reason: Row matches, but filename and page 1 not in evidence._
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): - Calculation (Sheet: Income Statement, page 1, £000): 156,240 (Revenue) + (-102,880) (Cost of sales) = 53,360 (Gross profit); 53,360 + (-18,240) (Distribution costs) + (-21,510) (Administrative expenses) = 13,610 (Operating profit, FY2026). [3] — _reason: _
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): Supporting quotes: “| Revenue | 156240 | 148610 | 139820 |  |  |”; “| Cost of sales | -102880 | -96470 | -92310 |  |  |”; “| Distribution costs | -18240 | -17380 | -16110 |  |  |”; “| Administrative expenses | -21510 | -20410 | -19280 |  |  |”. [3] — _reason: All quoted rows match the evidence exactly._
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): - Cross-check (Sheet: Segment Analysis, pages 2-3, £000): 8,940 (Fluid Handling) + 6,120 (Precision Seals) + 1,980 (Distribution & Service) + 1,360 (Industrial Coatings) = 18,400; 18,400 + (-4,790) (Central costs) = 13,610, consistent with the Income Statement (no conflict). [1] — _reason: _
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): Supporting quotes: “| Fluid Handling | 74890 | 71240 | 8940 | 9240 |”; “| Precision Seals | 41260 | 39880 | 6120 | 6780 |”; “| Distribution & Service | 26410 | 24600 | 1980 | 1990 |”; “| Industrial Coatings | 13680 | 12890 | 1360 | 1270 |”; “| Central costs | 0 | 0 | -4790 | -4930 |”. [1] — _reason: All quoted rows match the evidence exactly._
- `supported` (verifier=`entailment`, markers=`[1, 3]`, comps=`['c1']`): - The provided workbook extracts do not state an exact Excel cell reference for FY2026 operating profit on either sheet; therefore the exact cell reference cannot be given from the sources. [1] [3] — _reason: Neither extract shows any Excel cell references._

### Q28 (citation_evidence · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `103018.75` (server `103003`) | ret `4265.48` | gen `53780.5` | ver `14897.0`
- **Tokens & Cost:** gen `6508/655` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2575/380` (`$0.0` `known_free_tier`) | ledger delta `10118`

**Submitted Prompt:**
```text
Which slide in the Q3 business review reports the annualised procurement saving, and what is the exact wording of that claim?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Slide 5 (Q3 review)

- [c1] Which slide in the Q3 business review reports the annualised procurement saving? Q3_2026_Business_Review.pptx, Slide 5, page 5 (“Procurement — Tarnwell variation”) reports it: “## Slide 5” / “Procurement — Tarnwell variation”. [8] The deck is the Q3 2026 Business Review: “Q3 2026 Business Review” (Q3_2026_Business_Review.pptx, Slide 1, page 1). [11]
- [c2] Exact wording of that claim (Q3_2026_Business_Review.pptx, Slide 5, page 5): “• Annualised saving of £841k versus the pre-variation baseline”. [8]

Conflicting versions (sources do not state which governs for the underlying commercial terms; Slide 5 governs for the wording of the Q3 review claim): Slide 5 states “Price reduction of 4.5% applied to schedule prices” and “Variation deed executed 18 June 2026, effective 1 July 2026”. [8] Board minutes (21 October 2026, page 4) state “the price reduction applied from 1 August 2026”. [12] Internal Audit Report 2026 (page 3) states “the 4.0 per cent reduction agreed in 2026 brings the Charges broadly into line with the market median...”. [1]

Other sources (no Q3 annualised-saving slide claim): Board minutes (14 May 2026, page 2) note the principal polymer contract was not competitively tendered. [2] Board minutes (18 June 2026, page 2) confirm revised policy version 4.2 and £150,000 tender threshold. [3] Revised agreement Annex 3 (page 6) covers knowledge-transfer availability. [4] Board minutes (12 February 2026, page 1) report Sheffield storm damage, not procurement saving. [5] Procurement and Compliance Policy (page 2) shows “3. Definitions” only. [6] Product Technical Specifications (page 2) shows “3. Product family” only. [7] Internal Audit Report timeline (page 9) includes the F-01 single-source business case due 30 April 2027. [9] Original 2023 agreement (pages 6-7) includes rebate/reporting schedules, not the Q3 2026 saving claim. [10] FY2025 Annual Report (pages 3-4) discusses procurement governance/inventory, not the Q3 2026 saving claim. [13] FY2026 Annual Report (pages 9-12) notes internal audit findings and revised procurement policy, not the Q3 2026 saving slide claim. [14] Revised agreement section 12 (pages 3-4) covers relationship management/transition, not an annualised saving claim. [15] Procurement and Compliance Policy (page 2) shows “2. Scope” only. [16]
```

**Citations:**
- `[1]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[2]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 14 May 2026`, verified: `verified`): "3. Internal audit. F. Adeyemi presented the interim findings on procurement. The Committee noted that the principal polymer contract had not been competitively tendered and asked that the position be addressed through th"
- `[3]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "3. Procurement policy. The Head of Procurement confirmed that the revised policy (version 4.2) had been in force since 1 January 2026 and that the tender threshold was now \u00a3150,000. The board noted that the 2023 agreemen"
- `[4]` `Supplier_Agreement_Revised_2026.docx` p.6–6 (section: `Annex 3 — Transition obligations`, verified: `verified`): "3. The Supplier shall make its technical staff available for knowledge transfer for up to 10 Business Days, at the Supplier's cost where the request follows a termination for cause."
- `[5]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "3. Storm damage. The Chief Financial Officer reported that the storm of 18 January had damaged the roof of Bay 3 at Sheffield. Production had resumed after four days. The estimated cost was \u00a30.4m, of which \u00a30.31m was exp"
- `[6]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "3. Definitions"
- `[7]` `Product_Technical_Specifications.pdf` p.2–2 (section: `None`, verified: `verified`): "3. Product family"
- `[8]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[9]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "| Date | Milestone | Owner |\n| --- | --- | --- |\n| 20 Nov 2026 | Duplicate payment report reconfigured (F-06 closed) | Group Financial Controller |\n| 30 Nov 2026 | Monthly rebate accrual live (F-02) | Group Financial Con"
- `[10]` `Supplier_Agreement_Original_2023.pdf` p.6–7 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "The quality target is not more than 250 defective parts per million.\n3  The Supplier shall submit a corrective action plan within ten Business Days of a written request following any month in which either target is misse"
- `[11]` `Q3_2026_Business_Review.pptx` p.1–1 (section: `Slide 1`, verified: `verified`): "## Slide 1\nQ3 2026 Business Review\nKestrelvale Manufacturing Ltd \u00b7 22 October 2026 \u00b7 Board and senior leadership"
- `[12]` `Board_Meeting_Minutes_2026.docx` p.4–4 (section: `Meeting held 21 October 2026`, verified: `verified`): "4. Procurement. The Head of Procurement reported that the variation deed had been executed and that the price reduction applied from 1 August 2026. He confirmed that the saving would be reported to the board on an annual"
- `[13]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[14]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[15]` `Supplier_Agreement_Revised_2026.docx` p.3–4 (section: `12. Relationship management and transition`, verified: `verified`): "## 12. Relationship management and transition\n12.1 Each party shall appoint a relationship manager with authority to resolve operational issues.\nThe Customer's relationship manager is the Head of Procurement, and the Sup"
- `[16]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "2. Scope"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[8]`, comps=`['c1']`): Q3_2026_Business_Review.pptx, Slide 5, page 5 (“Procurement — Tarnwell variation”) reports it: “## Slide 5” / “Procurement — Tarnwell variation”. [8] — _reason: Evidence shows Slide 5 and 'Procurement — Tarnwell variation' heading._
- `supported` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): The deck is the Q3 2026 Business Review: “Q3 2026 Business Review” (Q3_2026_Business_Review.pptx, Slide 1, page 1). [11] — _reason: Slide 1 evidence states 'Q3 2026 Business Review' and deck details._
- `supported` (verifier=`entailment`, markers=`[8]`, comps=`['c2']`): - [c2] Exact wording of that claim (Q3_2026_Business_Review.pptx, Slide 5, page 5): “• Annualised saving of £841k versus the pre-variation baseline”. [8] — _reason: Exact quoted annualised saving bullet appears in evidence._
- `partial` (verifier=`entailment`, markers=`[8]`, comps=`['c1', 'c2']`): Conflicting versions (sources do not state which governs for the underlying commercial terms; Slide 5 governs for the wording of the Q3 review claim): Slide 5 states “Price reduction of 4.5% applied to schedule prices” and “Variation deed executed 18 June 2026, effective 1 July 2026”. [8] — _reason: Quoted facts supported; 'conflicting versions/governs' framing not in evidence._
- `unsupported` (verifier=`lexical`, markers=`[12]`, comps=`['c1']`): Board minutes (21 October 2026, page 4) state “the price reduction applied from 1 August 2026”. [12] — _reason: _
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): Internal Audit Report 2026 (page 3) states “the 4.0 per cent reduction agreed in 2026 brings the Charges broadly into line with the market median...”. [1] — _reason: Evidence states 4.0 per cent reduction brings charges near market median._
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c1']`): Other sources (no Q3 annualised-saving slide claim): Board minutes (14 May 2026, page 2) note the principal polymer contract was not competitively tendered. [2] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): Board minutes (18 June 2026, page 2) confirm revised policy version 4.2 and £150,000 tender threshold. [3] — _reason: _
- `partial` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): Revised agreement Annex 3 (page 6) covers knowledge-transfer availability. [4] — _reason: Knowledge-transfer availability supported; Annex 3/page 6 location not shown._
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): Board minutes (12 February 2026, page 1) report Sheffield storm damage, not procurement saving. [5] — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): Procurement and Compliance Policy (page 2) shows “3. — _reason: _
- `supported` (verifier=`entailment`, markers=`[6]`, comps=`['c1']`): Definitions” only. [6] — _reason: Evidence contains '3. Definitions'._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): Product Technical Specifications (page 2) shows “3. — _reason: _
- `supported` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): Product family” only. [7] — _reason: Evidence contains '3. Product family'._
- `supported` (verifier=`entailment`, markers=`[9]`, comps=`['c1']`): Internal Audit Report timeline (page 9) includes the F-01 single-source business case due 30 April 2027. [9] — _reason: Timeline table includes F-01 single-source business case due 30 April 2027._
- `unsupported` (verifier=`lexical`, markers=`[10]`, comps=`['c1']`): Original 2023 agreement (pages 6-7) includes rebate/reporting schedules, not the Q3 2026 saving claim. [10] — _reason: _
- `supported` (verifier=`entailment`, markers=`[13]`, comps=`['c1']`): FY2025 Annual Report (pages 3-4) discusses procurement governance/inventory, not the Q3 2026 saving claim. [13] — _reason: Evidence discusses procurement governance/inventory; no Q3 2026 saving claim present._
- `unsupported` (verifier=`lexical`, markers=`[14]`, comps=`['c1']`): FY2026 Annual Report (pages 9-12) notes internal audit findings and revised procurement policy, not the Q3 2026 saving slide claim. [14] — _reason: _
- `supported` (verifier=`entailment`, markers=`[15]`, comps=`['c1']`): Revised agreement section 12 (pages 3-4) covers relationship management/transition, not an annualised saving claim. [15] — _reason: Evidence shows section 12 relationship management/transition; no saving claim._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): Procurement and Compliance Policy (page 2) shows “2. — _reason: _
- `supported` (verifier=`entailment`, markers=`[16]`, comps=`['c1']`): Scope” only. [16] — _reason: Evidence contains '2. Scope'._

### Q29 (citation_evidence · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `70299.2` (server `70283`) | ret `2513.06` | gen `38592.62` | ver `14922.0`
- **Tokens & Cost:** gen `13423/333` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `1258/61` (`$0.0` `known_free_tier`) | ledger delta `17992`

**Submitted Prompt:**
```text
Quote the policy clause that requires Audit Committee ratification of single-source awards of £150,000 or more.

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Clause 5.3 (PRO-PR-004)

- Procurement and Compliance Policy (Procurement_and_Compliance_Policy.pdf, page 3, clause 5.3): “5.3 Single-source awards with an estimated annual value of £150,000 or more require the written approval of the Chief Financial Officer and ratification by the Audit Committee at its next scheduled meeting.” [1]
- Conflicting wording in the same policy roles table (Procurement_and_Compliance_Policy.pdf, page 5): “| Audit Committee | Ratifies single-source awards above £150,000 and exceptions above £500,000 |” (“above £150,000” vs. “£150,000 or more” in clause 5.3); the sources do not state which wording governs. [1] [3]
- Internal Audit Report 2026 references this requirement (Internal_Audit_Report_2026.pdf, page 3): “Present it to the Audit Committee for ratification under clause 5.3.” [2] It also tests: “C-02 single-source / approval | CFO approval and Audit Committee ratification | 8 | 1 | Partially effective”. [5]
- Other provided documents reference procurement/single-source controls or the £150,000 threshold but do not quote clause 5.3’s ratification wording (e.g., board minutes note the £150,000 tender threshold under revised policy version 4.2; FY2026 annual report notes the revised procurement policy and internal audit findings). [6] [8] [12] [20] [24]
```

**Citations:**
- `[1]` `Procurement_and_Compliance_Policy.pdf` p.3–3 (section: `None`, verified: `verified`): "5.2 The business case for a single-source award must set out the technical or commercial reason, the alternatives considered, the proposed price benchmark and the duration of the proposed award.\n5.3 Single-source awards "
- `[2]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[3]` `Procurement_and_Compliance_Policy.pdf` p.5–5 (section: `None`, verified: `verified`): "| Role | Responsibility |\n| --- | --- |\n| Board | Approves this policy and contracts above \u00a31,500,000 |\n| Audit Committee | Ratifies single-source awards above \u00a3150,000 and exceptions above \u00a3500,000 |\n| Chief Financial O"
- `[5]` `Internal_Audit_Report_2026.pdf` p.6–6 (section: `None`, verified: `verified`): "4.1 The table below summarises the controls tested, the sample size and the conclusion for each.\nA conclusion of \u201cpartially effective\u201d indicates that the control operated in some but not all sampled instances.\nControl te"
- `[6]` `Procurement_and_Compliance_Policy.pdf` p.2–3 (section: `None`, verified: `partial`): "Page 2 of 8\n4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.\n4."
- `[8]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[12]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "3. Procurement policy. The Head of Procurement confirmed that the revised policy (version 4.2) had been in force since 1 January 2026 and that the tender threshold was now \u00a3150,000. The board noted that the 2023 agreemen"
- `[20]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "4. Procurement exception EX-2026-03. The Head of Procurement presented a request under clause 7 of PRO-PR-004 for an exception covering (a) the continuation of single-source supply from Tarnwell Polymers Ltd pending exec"
- `[24]` `Internal_Audit_Report_2026.pdf` p.4–4 (section: `None`, verified: `verified`): "Criteria.\nClause 8.2 of PRO-PR-004 requires a purchase order to be raised before the supplier's invoice is received, and prohibits payment where there is no matching purchase order.\nCause.\nTwo of the three orders related"

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): - Procurement and Compliance Policy (Procurement_and_Compliance_Policy.pdf, page 3, clause 5.3): “5.3 Single-source awards with an estimated annual value of £150,000 or more require the written approval of the Chief Financial Officer and ratification by the Audit Committee at its next scheduled meeting.” [1] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1, 3]`, comps=`['c1']`): - Conflicting wording in the same policy roles table (Procurement_and_Compliance_Policy.pdf, page 5): “| Audit Committee | Ratifies single-source awards above £150,000 and exceptions above £500,000 |” (“above £150,000” vs. “£150,000 or more” in clause 5.3); the sources do not state which wording governs. [1] [3] — _reason: _
- `supported` (verifier=`entailment`, markers=`[2, 5]`, comps=`['c1']`): - Internal Audit Report 2026 references this requirement (Internal_Audit_Report_2026.pdf, page 3): “Present it to the Audit Committee for ratification under clause 5.3.” [2] It also tests: “C-02 single-source / approval | CFO approval and Audit Committee ratification | 8 | 1 | Partially effective”. [5] — _reason: Both quoted passages appear verbatim in cited evidence._
- `partial` (verifier=`entailment`, markers=`[6, 8, 12, 20, 24]`, comps=`['c1']`): - Other provided documents reference procurement/single-source controls or the £150,000 threshold but do not quote clause 5.3’s ratification wording (e.g., board minutes note the £150,000 tender threshold under revised policy version 4.2; FY2026 annual report notes the revised procurement policy and internal audit findings). [6] [8] [12] [20] [24] — _reason: Annual report evidence omits mention of internal audit findings._

### Q30 (citation_evidence · hard)

- **Status:** `supported` | **Fully Grounded:** `True` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `37650.74` (server `37637`) | ret `153.61` | gen `23084.27` | ver `4827.0`
- **Tokens & Cost:** gen `7575/126` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `1160/59` (`$0.0` `known_free_tier`) | ledger delta `11489`

**Submitted Prompt:**
```text
Quote the auditor's conclusion on going concern in the FY2026 annual report and give its page number.

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Going concern conclusion, page 14

- FY2026 Annual Report (FY2026_Annual_Report.pdf), page 14, “Conclusions relating to going concern”: “In auditing the financial statements, we have concluded that the directors' use of the going concern basis of accounting is appropriate.” [2]
- “Based on the work we have performed, we have not identified any material uncertainties relating to events or conditions that may cast significant doubt on the group's ability to continue as a going concern for a period of at least twelve months from the date of approval of these financial statements.” [2]
```

**Citations:**
- `[2]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[2]`, comps=`['c1']`): - FY2026 Annual Report (FY2026_Annual_Report.pdf), page 14, “Conclusions relating to going concern”: “In auditing the financial statements, we have concluded that the directors' use of the going concern basis of accounting is appropriate.” [2] — _reason: Quote, section, report, and page match evidence._
- `supported` (verifier=`entailment`, markers=`[2]`, comps=`['c1']`): - “Based on the work we have performed, we have not identified any material uncertainties relating to events or conditions that may cast significant doubt on the group's ability to continue as a going concern for a period of at least twelve months from the date of approval of these financial statements.” [2] — _reason: Claim quote appears verbatim in evidence._

### Q31 (misleading_premise · easy)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `57951.36` (server `57939`) | ret `2644.83` | gen `34071.27` | ver `8608.0`
- **Tokens & Cost:** gen `12004/179` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2407/149` (`$0.0` `known_free_tier`) | ledger delta `16902`

**Submitted Prompt:**
```text
Why did Kestrelvale change its external auditor during 2026?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: No auditor change evidenced

The provided sources do not show that Kestrelvale changed its external auditor during 2026, so the reason for such a change cannot be determined from these documents. [1] [26] [28] [29]

- FY2025 annual report identifies the auditor as: “Auditor Harrowgate Audit LLP, Sheffield”. [26]
- FY2026 annual report includes an independent auditor’s report signed: “Harrowgate Audit LLP Chartered Accountants and Statutory Auditor Sheffield, United Kingdom 11 March 2027”. [29]
- FY2026 governance states: “The committee reviewed the external auditor's independence and recommended reappointment.” [28]
- Internal Audit Report 2026 states: “We did not rely on the work of the external auditor.” and does not report any external auditor change. [1]
```

**Citations:**
- `[1]` `Internal_Audit_Report_2026.pdf` p.2–3 (section: `None`, verified: `verified`): "2.1 The scope covered: supplier onboarding and due diligence; competitive tendering and single-source approvals; contract terms and liability caps; purchase order discipline; invoice matching and payment; duplicate payme"
- `[26]` `FY2025_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 12 March 2026\nThis document contains forward-looking statements.\nActual outcomes may differ material"
- `[28]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[29]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[1, 26, 28, 29]`, comps=`['c1']`): The provided sources do not show that Kestrelvale changed its external auditor during 2026, so the reason for such a change cannot be determined from these documents. [1] [26] [28] [29] — _reason: Sources show same auditor and reappointment; no change reported._
- `supported` (verifier=`entailment`, markers=`[26]`, comps=`['c1']`): - FY2025 annual report identifies the auditor as: “Auditor Harrowgate Audit LLP, Sheffield”. [26] — _reason: FY2025 report lists Harrowgate Audit LLP as auditor._
- `supported` (verifier=`entailment`, markers=`[29]`, comps=`['c1']`): - FY2026 annual report includes an independent auditor’s report signed: “Harrowgate Audit LLP Chartered Accountants and Statutory Auditor Sheffield, United Kingdom 11 March 2027”. [29] — _reason: FY2026 auditor report is signed by Harrowgate Audit LLP._
- `supported` (verifier=`entailment`, markers=`[28]`, comps=`['c1']`): - FY2026 governance states: “The committee reviewed the external auditor's independence and recommended reappointment.” [28] — _reason: Governance section states committee recommended reappointment._
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - Internal Audit Report 2026 states: “We did not rely on the work of the external auditor.” and does not report any external auditor change. [1] — _reason: Report includes quoted statement and mentions no auditor change._

### Q32 (misleading_premise · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `89369.65` (server `89356`) | ret `2924.27` | gen `51457.51` | ver `20008.0`
- **Tokens & Cost:** gen `10609/588` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `3462/0` (`$0.0` `known_free_tier`) | ledger delta `16503`

**Submitted Prompt:**
```text
What was the financial impact of the fire at the Leeds distribution centre in July 2026?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not in sources

The provided sources do not report a fire at the Leeds distribution centre in July 2026, and they contain no financial impact for such an event. [1] [11] [19] [21] [24] [27] [28] [30]

- FY2026 Annual Report (FY2026_Annual_Report.pdf, page 5, Distribution/Manufacturing): reports Leeds distribution centre operations but no July 2026 fire (“The Leeds distribution centre handled 45,600 order lines, up 10.7%.”). [1] It reports a different 2026 disruption: “The January 2026 storm interruption cost £0.4m, of which £0.31m was recovered from insurers in November 2026.” [1]
- FY2025 Annual Report (FY2025_Annual_Report.pdf, page 4, Market and operational review): reports Leeds distribution centre operations and a January 2026 storm incident, not a July 2026 Leeds fire (“The Leeds distribution centre handled 41,200 order lines in 2025, up 9.4%.”; “A roof failure in Bay 3 during a storm in January 2026 interrupted production for four days; the incident occurred after the balance sheet date and is described in note 18.”). [21]
- Q3 2026 Business Review (Q3_2026_Business_Review.pptx, Slide 3, page 3; Slide 5, page 5): covers the nine months to 30 September 2026 and procurement, but reports no fire or Leeds distribution centre incident (“Revenue for the nine months to 30 September 2026 was £116.9m against £111.2m in the prior year.”; “Procurement — Tarnwell variation”). [19] [11]
- Board minutes (Board_Meeting_Minutes_2026.docx, 16 July 2026, page 3; 10 September 2026, page 3; 3 December 2026, page 5): cover meetings around and after July 2026 and report no Leeds fire (“The Chief Financial Officer confirmed that the variation deed with Tarnwell Polymers Ltd had been executed on 18 June 2026...” [30]; “The Chief Financial Officer confirmed that the Tarnwell rebate had not been accrued...” [28]; “No data loss had occurred.” [24]). [30] [28] [24]
- FY2026 Annual Report (FY2026_Annual_Report.pdf, page 11, Directors' report, Post balance sheet events): does not disclose a July 2026 Leeds fire (“No other events requiring disclosure occurred between the balance sheet date and the date of approval of these financial statements.”). [27]
```

**Citations:**
- `[1]` `FY2026_Annual_Report.pdf` p.4–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.\nDaniel Okafor\nChief E"
- `[11]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[19]` `Q3_2026_Business_Review.pptx` p.3–3 (section: `Slide 3`, verified: `verified`): "## Slide 3\nTrading performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\nREVENUE (9M)\n\u00a3116.9m\n+6.1% vs prior year\nGROSS MARGIN\n34.1%\n\u2212104 bps\nOPERATING PROFIT (9M)\n\u00a39.8m\n\u22127.4%\nORDER INTAKE\n\u00a3124.6m\n+8.7%\nORD"
- `[21]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[24]` `Board_Meeting_Minutes_2026.docx` p.5–5 (section: `Meeting held 3 December 2026`, verified: `verified`): "6. Cyber and data. The Chief Financial Officer reported that the penetration test commissioned in July had identified two medium-severity issues in the new ERP environment, both remediated. No data loss had occurred."
- `[27]` `FY2026_Annual_Report.pdf` p.11–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nDividends\nAn interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (\u00a31,240,000).\nThe directors"
- `[28]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 10 September 2026`, verified: `verified`): "2. Rebate accrual. The Chief Financial Officer confirmed that the Tarnwell rebate had not been accrued in the management accounts for the nine months to 30 September 2026 and that a monthly accrual would be introduced. T"
- `[30]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 16 July 2026`, verified: `verified`): "1. Minutes of 18 June 2026 were approved. The Chief Financial Officer confirmed that the variation deed with Tarnwell Polymers Ltd had been executed on 18 June 2026 and that the revised terms applied from 1 July 2026, wi"

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[1, 11, 19, 21, 24, 27, 28, 30]`, comps=`['c1']`): The provided sources do not report a fire at the Leeds distribution centre in July 2026, and they contain no financial impact for such an event. [1] [11] [19] [21] [24] [27] [28] [30] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - FY2026 Annual Report (FY2026_Annual_Report.pdf, page 5, Distribution/Manufacturing): reports Leeds distribution centre operations but no July 2026 fire (“The Leeds distribution centre handled 45,600 order lines, up 10.7%.”). [1] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): It reports a different 2026 disruption: “The January 2026 storm interruption cost £0.4m, of which £0.31m was recovered from insurers in November 2026.” [1] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[21]`, comps=`['c1']`): - FY2025 Annual Report (FY2025_Annual_Report.pdf, page 4, Market and operational review): reports Leeds distribution centre operations and a January 2026 storm incident, not a July 2026 Leeds fire (“The Leeds distribution centre handled 41,200 order lines in 2025, up 9.4%.”; “A roof failure in Bay 3 during a storm in January 2026 interrupted production for four days; the incident occurred after the balance sheet date and is described in note 18.”). [21] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[19, 11]`, comps=`['c1']`): - Q3 2026 Business Review (Q3_2026_Business_Review.pptx, Slide 3, page 3; Slide 5, page 5): covers the nine months to 30 September 2026 and procurement, but reports no fire or Leeds distribution centre incident (“Revenue for the nine months to 30 September 2026 was £116.9m against £111.2m in the prior year.”; “Procurement — Tarnwell variation”). [19] [11] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[30, 28, 24]`, comps=`['c1']`): - Board minutes (Board_Meeting_Minutes_2026.docx, 16 July 2026, page 3; 10 September 2026, page 3; 3 December 2026, page 5): cover meetings around and after July 2026 and report no Leeds fire (“The Chief Financial Officer confirmed that the variation deed with Tarnwell Polymers Ltd had been executed on 18 June 2026...” [30]; “The Chief Financial Officer confirmed that the Tarnwell rebate had not been accrued...” [28]; “No data loss had occurred.” [24]). [30] [28] [24] — _reason: _
- `error` (verifier=`entailment`, markers=`[27]`, comps=`['c1']`): - FY2026 Annual Report (FY2026_Annual_Report.pdf, page 11, Directors' report, Post balance sheet events): does not disclose a July 2026 Leeds fire (“No other events requiring disclosure occurred between the balance sheet date and the date of approval of these financial statements.”). [27] — _reason: verification timed out after 20s_

### Q33 (misleading_premise · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `124867.95` (server `124854`) | ret `4610.54` | gen `70161.19` | ver `20005.0`
- **Tokens & Cost:** gen `6089/1544` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2680/0` (`$0.0` `known_free_tier`) | ledger delta `10313`

**Submitted Prompt:**
```text
Since the 2026 variation removed the volume rebate scheme, what replaced it?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Tiered rebate replaced volume rebate

**[c1] Whether the 2026 variation removed the volume rebate scheme (evidence [1], [3], [5], [7], [9]):**
- Supplier Agreement Original 2023 (Supplier_Agreement_Original_2023.pdf, page 3, clause 8): “8. Volume rebate Framework Supply Agreement — Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd · 08841267 Page 3 of 8” [3]. The provided excerpt does not state the original rebate terms beyond this heading [3].
- Supplier Agreement Revised 2026 (Supplier_Agreement_Revised_2026.docx, page 2, section 4. Rebate): “4.1 Clause 8.2 of the Original Agreement and Schedule 4 are deleted and replaced with the provisions set out in Schedule A to this Deed.” [15]. This supports deletion/replacement of Clause 8.2 and Schedule 4; the sources do not provide Schedule A or state that all rebate arrangements were removed [15].
- Q3 2026 Business Review (Q3_2026_Business_Review.pptx, page 5, Slide 5): “Variation deed executed 18 June 2026, effective 1 July 2026” and “Tiered rebate now 1.0% to 2.0% above £15.0m of annual spend” [5].
- Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 3): “Under the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced value above £15.0m.” [9].
- Board Meeting Minutes 2026 (Board_Meeting_Minutes_2026.docx, page 2, 18 June 2026): “The board noted that the 2023 agreement predated the policy and that compliance would be assessed at the next variation.” [7]. This does not address rebate removal/replacement [7].
- FY2025 Annual Report (FY2025_Annual_Report.pdf, pages 3-4): no volume rebate scheme or 2026 variation is stated [1].

**[c2] What replaced it (evidence [2], [4], [6], [8], [10], plus other relevant sources):**
- Supplier Agreement Revised 2026 (Supplier_Agreement_Revised_2026.docx, page 2, section 4. Rebate): “4.1 Clause 8.2 of the Original Agreement and Schedule 4 are deleted and replaced with the provisions set out in Schedule A to this Deed.” “4.2 The revised rebate applies to the Contract Year commencing 1 March 2026 and to each subsequent Contract Year.” [15]. The replacement Schedule A provisions are not included in the provided sources [15].
- Q3 2026 Business Review (Q3_2026_Business_Review.pptx, page 5, Slide 5): “Tiered rebate now 1.0% to 2.0% above £15.0m of annual spend” [5].
- Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 3): “Under the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced value above £15.0m.” [9].
- FY2026 Annual Report (FY2026_Annual_Report.pdf, page 13): “The revised agreement with Tarnwell Polymers Ltd introduces tiered rebates of 1.0% to 2.0% above £15.0m of annual invoiced value.” [13].
- Supplier Agreement Revised 2026 (Supplier_Agreement_Revised_2026.docx, pages 2-3, section 7): this section covers delivery/payment/indexation changes, not the rebate replacement (“Products shall be delivered DDP Kestrelvale Leeds (Incoterms 2020)...”; “replacing “60 days” with “45 days””; “The Charges may be adjusted once in each Contract Year... subject to a cap of 3 per cent...”) [2].
- FY2025 Annual Report (FY2025_Annual_Report.pdf, pages 6-7): no rebate replacement is stated [4].
- Procurement and Compliance Policy (Procurement_and_Compliance_Policy.pdf, pages 1-2): no rebate replacement is stated; it sets procurement/compliance standards [6].
- Product Technical Specifications (Product_Technical_Specifications.pdf, page 2): no rebate replacement is stated; it defines KV-440/KV-440X requirements [8].
- Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 6): “5. IT general controls and reporting” only; no rebate replacement detail is stated [10].

**Conflicting figures/positions in sources (reported as stated):**
- Rebate threshold/tier: Q3 2026 Business Review (Q3_2026_Business_Review.pptx, page 5, Slide 5) states “Tiered rebate now 1.0% to 2.0% above £15.0m of annual spend” [5], while Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 3) states “rebate... is 1.0 per cent of annual invoiced value above £15.0m” [9]. FY2026 Annual Report (FY2026_Annual_Report.pdf, page 13) states “tiered rebates of 1.0% to 2.0% above £15.0m of annual invoiced value” [13].
- Money figures flagged as conflicting: Q3 2026 Business Review (Q3_2026_Business_Review.pptx, page 5, Slide 5) includes “£15.0m” [5]; Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 3) includes “£17.94m” and “approximately £134,550 (nine-twelfths of the annual rebate)” [9]. Board Meeting Minutes 2026 (Board_Meeting_Minutes_2026.docx, page 2) includes “£150,000” [7]; Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 3) includes “£17.94m” [9].

**Other provided sources (not answering c1/c2):** Board Meeting Minutes 2026 (Board_Meeting_Minutes_2026.docx, page 1) records Audit Committee ratification of exception EX-2026-03, not rebate replacement [11]. Procurement and Compliance Policy (Procurement_and_Compliance_Policy.pdf, page 2) states policy purpose/legal context, not rebate replacement [12]. FY2026 Annual Report (FY2026_Annual_Report.pdf, page 18) states tax-rate information, not rebate replacement [14]. Supplier Agreement Original 2023 (Supplier_Agreement_Original_2023.pdf, page 3, clause 6) covers delivery/risk/title, not rebate replacement [16].
```

**Citations:**
- `[1]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[2]` `Supplier_Agreement_Revised_2026.docx` p.2–3 (section: `7. Delivery, payment and indexation`, verified: `verified`): "## 7. Delivery, payment and indexation\n7.1 Clause 6.2 shall be deleted and replaced with: \u201cProducts shall be delivered DDP Kestrelvale Leeds (Incoterms 2020) to the Customer's distribution centre at Leeds.\u201d\n7.2 Clause 5."
- `[3]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "8. Volume rebate Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267 Page 3 of 8"
- `[4]` `FY2025_Annual_Report.pdf` p.6–7 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Rest of world 15,480 15,000 +3.2%\nTotal revenue 148,610 139,820 +6.3%\nNo single customer represented more than 10% of revenue in either year.\nThe ten largest customers accounted for 34% of revenue (2024: 36%).\nCash flow "
- `[5]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[6]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[7]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "3. Procurement policy. The Head of Procurement confirmed that the revised policy (version 4.2) had been in force since 1 January 2026 and that the tender threshold was now \u00a3150,000. The board noted that the 2023 agreemen"
- `[8]` `Product_Technical_Specifications.pdf` p.2–2 (section: `None`, verified: `verified`): "1.1 This specification defines the design, materials, performance, testing and marking requirements for the KV-440 and KV-440X valve series.\nIt applies to valve bodies supplied as castings or as fully assembled valves wi"
- `[9]` `Internal_Audit_Report_2026.pdf` p.3–4 (section: `None`, verified: `verified`): "Owner: Tomasz Wieczorek.\nDue: 30 April 2027.\nF-02 \u2014 FY2026 rebate not accrued (Medium) Condition.\nUnder the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced va"
- `[10]` `Internal_Audit_Report_2026.pdf` p.6–6 (section: `None`, verified: `verified`): "5. IT general controls and reporting"
- `[11]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 14 May 2026`, verified: `verified`): "1. Audit Committee report. P. Raghunathan reported that the Audit Committee had met on 7 May 2026 and had RATIFIED exception EX-2026-03 approved by the board on 12 February 2026, noting that the arrangement was temporary"
- `[12]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "1.1 This policy sets out the minimum standards that apply to the purchase of goods and services by Kestrelvale Manufacturing Ltd and its subsidiaries.\nIt exists to ensure that the group obtains value for money, manages s"
- `[13]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[14]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The effective tax rate was 25.0% (2025: 26.8%).\nThe reduction reflects the full-year effect of the increased capital allowances claim on the machining investment and a \u00a30.2m deferred tax credit on the ERP intangible."
- `[15]` `Supplier_Agreement_Revised_2026.docx` p.2–2 (section: `4. Rebate`, verified: `verified`): "## 4. Rebate\n4.1 Clause 8.2 of the Original Agreement and Schedule 4 are deleted and replaced with the provisions set out in Schedule A to this Deed.\n4.2 The revised rebate applies to the Contract Year commencing 1 March"
- `[16]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "6. Delivery, risk and title 6.1  Time of delivery is of the essence for all Products. 6.2  Products shall be delivered DAP Leeds (Incoterms 2020) to the Customer's distribution centre at Leeds, or to such other address a"

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[1, 3, 5, 7, 9]`, comps=`['c1']`): **[c1] Whether the 2026 variation removed the volume rebate scheme (evidence [1], [3], [5], [7], [9]):** — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): - Supplier Agreement Original 2023 (Supplier_Agreement_Original_2023.pdf, page 3, clause 8): “8. — _reason: _
- `error` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): Volume rebate Framework Supply Agreement — Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd · 08841267 Page 3 of 8” [3]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): The provided excerpt does not state the original rebate terms beyond this heading [3]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - Supplier Agreement Revised 2026 (Supplier_Agreement_Revised_2026.docx, page 2, section 4. — _reason: _
- `error` (verifier=`entailment`, markers=`[15]`, comps=`['c2', 'c1']`): Rebate): “4.1 Clause 8.2 of the Original Agreement and Schedule 4 are deleted and replaced with the provisions set out in Schedule A to this Deed.” [15]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[15]`, comps=`['c1']`): This supports deletion/replacement of Clause 8.2 and Schedule 4; the sources do not provide Schedule A or state that all rebate arrangements were removed [15]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): - Q3 2026 Business Review (Q3_2026_Business_Review.pptx, page 5, Slide 5): “Variation deed executed 18 June 2026, effective 1 July 2026” and “Tiered rebate now 1.0% to 2.0% above £15.0m of annual spend” [5]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[9]`, comps=`['c1']`): - Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 3): “Under the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced value above £15.0m.” [9]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[7]`, comps=`['c1']`): - Board Meeting Minutes 2026 (Board_Meeting_Minutes_2026.docx, page 2, 18 June 2026): “The board noted that the 2023 agreement predated the policy and that compliance would be assessed at the next variation.” [7]. — _reason: _
- `error` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): This does not address rebate removal/replacement [7]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): - FY2025 Annual Report (FY2025_Annual_Report.pdf, pages 3-4): no volume rebate scheme or 2026 variation is stated [1]. — _reason: _
- `error` (verifier=`entailment`, markers=`[2, 4, 6, 8, 10]`, comps=`['c2']`): **[c2] What replaced it (evidence [2], [4], [6], [8], [10], plus other relevant sources):** — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - Supplier Agreement Revised 2026 (Supplier_Agreement_Revised_2026.docx, page 2, section 4. — _reason: _
- `error` (verifier=`entailment`, markers=`[15]`, comps=`['c1', 'c2']`): Rebate): “4.1 Clause 8.2 of the Original Agreement and Schedule 4 are deleted and replaced with the provisions set out in Schedule A to this Deed.” “4.2 The revised rebate applies to the Contract Year commencing 1 March 2026 and to each subsequent Contract Year.” [15]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[15]`, comps=`['c1']`): The replacement Schedule A provisions are not included in the provided sources [15]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): - Q3 2026 Business Review (Q3_2026_Business_Review.pptx, page 5, Slide 5): “Tiered rebate now 1.0% to 2.0% above £15.0m of annual spend” [5]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[9]`, comps=`['c1']`): - Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 3): “Under the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced value above £15.0m.” [9]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[13]`, comps=`['c1']`): - FY2026 Annual Report (FY2026_Annual_Report.pdf, page 13): “The revised agreement with Tarnwell Polymers Ltd introduces tiered rebates of 1.0% to 2.0% above £15.0m of annual invoiced value.” [13]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): - Supplier Agreement Revised 2026 (Supplier_Agreement_Revised_2026.docx, pages 2-3, section 7): this section covers delivery/payment/indexation changes, not the rebate replacement (“Products shall be delivered DDP Kestrelvale Leeds (Incoterms 2020)...”; “replacing “60 days” with “45 days””; “The Charges may be adjusted once in each Contract Year... — _reason: _
- `error` (verifier=`entailment`, markers=`[2]`, comps=`['c2']`): subject to a cap of 3 per cent...”) [2]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c2']`): - FY2025 Annual Report (FY2025_Annual_Report.pdf, pages 6-7): no rebate replacement is stated [4]. — _reason: _
- `error` (verifier=`entailment`, markers=`[6]`, comps=`['c2']`): - Procurement and Compliance Policy (Procurement_and_Compliance_Policy.pdf, pages 1-2): no rebate replacement is stated; it sets procurement/compliance standards [6]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[8]`, comps=`['c2']`): - Product Technical Specifications (Product_Technical_Specifications.pdf, page 2): no rebate replacement is stated; it defines KV-440/KV-440X requirements [8]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 6): “5. — _reason: _
- `error` (verifier=`entailment`, markers=`[10]`, comps=`['c2']`): IT general controls and reporting” only; no rebate replacement detail is stated [10]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): - Rebate threshold/tier: Q3 2026 Business Review (Q3_2026_Business_Review.pptx, page 5, Slide 5) states “Tiered rebate now 1.0% to 2.0% above £15.0m of annual spend” [5], while Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 3) states “rebate... — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[9]`, comps=`['c1']`): is 1.0 per cent of annual invoiced value above £15.0m” [9]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[13]`, comps=`['c1']`): FY2026 Annual Report (FY2026_Annual_Report.pdf, page 13) states “tiered rebates of 1.0% to 2.0% above £15.0m of annual invoiced value” [13]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[5, 9]`, comps=`['c1']`): - Money figures flagged as conflicting: Q3 2026 Business Review (Q3_2026_Business_Review.pptx, page 5, Slide 5) includes “£15.0m” [5]; Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 3) includes “£17.94m” and “approximately £134,550 (nine-twelfths of the annual rebate)” [9]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[7, 9]`, comps=`['c1']`): Board Meeting Minutes 2026 (Board_Meeting_Minutes_2026.docx, page 2) includes “£150,000” [7]; Internal Audit Report 2026 (Internal_Audit_Report_2026.pdf, page 3) includes “£17.94m” [9]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[11]`, comps=`['c1', 'c2']`): **Other provided sources (not answering c1/c2):** Board Meeting Minutes 2026 (Board_Meeting_Minutes_2026.docx, page 1) records Audit Committee ratification of exception EX-2026-03, not rebate replacement [11]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[12]`, comps=`['c2']`): Procurement and Compliance Policy (Procurement_and_Compliance_Policy.pdf, page 2) states policy purpose/legal context, not rebate replacement [12]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[14]`, comps=`['c2']`): FY2026 Annual Report (FY2026_Annual_Report.pdf, page 18) states tax-rate information, not rebate replacement [14]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[16]`, comps=`['c2']`): Supplier Agreement Original 2023 (Supplier_Agreement_Original_2023.pdf, page 3, clause 6) covers delivery/risk/title, not rebate replacement [16]. — _reason: _

### Q34 (misleading_premise · easy)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `128894.89` (server `128881`) | ret `5056.0` | gen `67618.79` | ver `27217.0`
- **Tokens & Cost:** gen `9224/657` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `6315/35` (`$0.0` `known_free_tier`) | ledger delta `19419`

**Submitted Prompt:**
```text
Why did Kestrelvale discontinue the KV-440 valve in 2026 after launching the KV-440X?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Discontinuation not stated

**[c1] Discontinuation of KV-440 in 2026 (not stated):** The supplied documents do not state that Kestrelvale discontinued the KV-440 valve in 2026 [1] [2] [4] [7] [11]. The FY2026 product-family appendix reports 2026 revenue for KV-440 valve bodies in 25 mm, 32 mm, 40 mm, and 50 mm sizes, alongside KV-440X 40 mm [4]. The FY2026 auditor’s inventory discussion states, “Inventories of £18.9m include £2.1m relating to the KV-440 baseline, which is being superseded for new installations.” [7]. The technical specification still shows KV-440 actuator/handwheel compatibility and ordering-code fields that include KV-440 [1] [2]. The original 2023 supplier agreement schedule still lists KV-440 body castings [11]. The declaration of conformity and segment/KPI reporting also cover KV-440/KV-440X or Fluid Handling performance without stating a KV-440 discontinuation [13] [14].

**[c2] KV-440X launch/release timing (stated):** The sources do state KV-440X release timing: “The KV-440X was released to series production on 12 September 2026 as revision C of this specification.” [15]. The FY2026 CEO review states, “Released the KV-440X valve to series production in September 2026; early orders total £2.3m.” [10]. The FY2025 annual report set the target “Release the KV-440X to series production H2 2026” [16]. The Q3 2026 review mentions “KV-440X launch costs absorbed” but does not give a launch date [5]. The revised supplier agreement adds KV-440X products, and the ordering/pressure-rating specification sections describe KV-440X, but these sources do not state the launch date [8] [2] [6].

**[c3] Reason for any discontinuation (not stated):** No reason for any KV-440 discontinuation is stated in the sources [3] [6] [9] [1] [12]. The product-family heading provides no discontinuation detail [3]. The pressure/temperature, flow-coefficient, actuator, and material/seal sections describe KV-440 and KV-440X requirements but do not state discontinuation or a rationale for discontinuation [6] [9] [1] [12].

**Conflicting values flagged in sources (reported, not resolved):** The FY2026 annual report contains different money figures in different contexts: “40,000,000 ordinary shares of £0.10 each in issue at 31 December 2026...” [4], while another FY2026 section states “converts the flat rebate into tiers of 1.0% to 2.0% above £15.0m of annual spend...” and “raises the liability cap from £250,000 to §750,000.” [10].
```

**Citations:**
- `[1]` `Product_Technical_Specifications.pdf` p.5–6 (section: `None`, verified: `verified`): "15.1 Manual operation is by a 120 mm handwheel with an anti-clockwise opening direction.\nThe stem accepts a 14 mm square drive for a portable actuator.\n15.2 The AC-40 pneumatic actuator is available for both models and i"
- `[2]` `Product_Technical_Specifications.pdf` p.6–6 (section: `None`, verified: `verified`): "16.1 The ordering code is constructed as model, nominal bore, connection type, seal option and accessory suffix.\nFor example, KV-440X-40-BSP-FFKM-PA denotes a 40 mm KV-440X with BSPP ports, FFKM seals and a pneumatic act"
- `[3]` `Product_Technical_Specifications.pdf` p.2–2 (section: `None`, verified: `verified`): "3. Product family"
- `[4]` `FY2026_Annual_Report.pdf` p.19–20 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The company has 40,000,000 ordinary shares of \u00a30.10 each in issue at 31 December 2026 (2025: 40,000,000).\nNo shares were issued, bought back or cancelled during the year.\nAppendix: revenue and gross profit by product fam"
- `[5]` `Q3_2026_Business_Review.pptx` p.4–4 (section: `Slide 4`, verified: `verified`): "## Slide 4\nSegment performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Fluid Handling: \u00a355.6m, +4.9%, margin held by surcharge recovery\n\u2022 Precision Seals: \u00a330.4m, +2.8%, KV-440X launch costs absorbed\n\u2022 "
- `[6]` `Product_Technical_Specifications.pdf` p.3–3 (section: `None`, verified: `verified`): "5.1 The maximum allowable working pressure (MAWP) is 25 bar for the KV-440 and 40 bar for the KV-440X at 20 \u00b0C, derated as set out below.\nMaximum allowable working pressure by temperature (bar)\nTemperature KV-440 KV-440X"
- `[7]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[8]` `Supplier_Agreement_Revised_2026.docx` p.5–5 (section: `Schedule B — Products added to Schedule 1`, verified: `verified`): "## Schedule B \u2014 Products added to Schedule 1\nWith effect from the Price Reduction Date, the following Products are added to Schedule 1 to the Original Agreement.\nThe Charges for these Products are derived by applying the"
- `[9]` `Product_Technical_Specifications.pdf` p.3–4 (section: `None`, verified: `verified`): "7.1 The table below states the flow coefficient (Cv) at the nominal bore.\nValues are measured at 20 \u00b0C with water and are stated for the fully open position.\nFlow coefficient by nominal bore\nNominal bore KV-440 Cv KV-440"
- `[10]` `FY2026_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.\nThis is the fourth consecutive year of dividend growth.\nThe board has also approved a \u00a34.2m investment in a th"
- `[11]` `Supplier_Agreement_Original_2023.pdf` p.6–6 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267\nSchedule 1 \u2014 Products\n| Product code | Description | Material | Nominal bore |\n| --- | --- | --- | --- |\n| TAR-SEAL-220-25 | PS-"
- `[12]` `Product_Technical_Specifications.pdf` p.2–3 (section: `None`, verified: `verified`): "Component KV-440 KV-440X\nBody and bonnet AISI 316L (1.4404) AISI 316L (1.4404), solution annealed\nStem AISI 316 (1.4401) AISI 316 (1.4401), rolled thread\nSeal FKM FFKM\nSeat PTFE PEEK\nBody casting standard EN 10213 EN 102"
- `[13]` `Product_Technical_Specifications.pdf` p.7–8 (section: `None`, verified: `verified`): "Appendix B \u2014 Declaration of conformity (extract)\nThe declaration supplied with each valve states: the manufacturer (Kestrelvale Manufacturing Ltd, Sheffield); the product description and model; the directive applied (201"
- `[14]` `FY2026_Annual_Report.pdf` p.6–8 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "At 31 December 2026 the group had a \u00a340.0m committed facility maturing 31 March 2029, of which \u00a316.0m was undrawn.\nCovenants were tested and met throughout the year, with headroom of 1.4 times on the net debt to EBITDA c"
- `[15]` `Product_Technical_Specifications.pdf` p.2–2 (section: `None`, verified: `verified`): "Model Nominal bore Connection Pressure class Seal\nKV-440-25 25 mm BSPP female PN25 FKM\nKV-440-32 32 mm BSPP female PN25 FKM\nKV-440-40 40 mm BSPP female PN25 FKM\nKV-440-50 50 mm Flanged EN 1092-1 PN25 FKM\nKV-440X-40 40 mm"
- `[16]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[1, 2, 4, 7, 11]`, comps=`['c1']`): **[c1] Discontinuation of KV-440 in 2026 (not stated):** The supplied documents do not state that Kestrelvale discontinued the KV-440 valve in 2026 [1] [2] [4] [7] [11]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): The FY2026 product-family appendix reports 2026 revenue for KV-440 valve bodies in 25 mm, 32 mm, 40 mm, and 50 mm sizes, alongside KV-440X 40 mm [4]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): The FY2026 auditor’s inventory discussion states, “Inventories of £18.9m include £2.1m relating to the KV-440 baseline, which is being superseded for new installations.” [7]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1, 2]`, comps=`['c1', 'c3']`): The technical specification still shows KV-440 actuator/handwheel compatibility and ordering-code fields that include KV-440 [1] [2]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[11]`, comps=`['c1']`): The original 2023 supplier agreement schedule still lists KV-440 body castings [11]. — _reason: _
- `error` (verifier=`entailment`, markers=`[13, 14]`, comps=`['c3', 'c2']`): The declaration of conformity and segment/KPI reporting also cover KV-440/KV-440X or Fluid Handling performance without stating a KV-440 discontinuation [13] [14]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[15]`, comps=`['c2']`): **[c2] KV-440X launch/release timing (stated):** The sources do state KV-440X release timing: “The KV-440X was released to series production on 12 September 2026 as revision C of this specification.” [15]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[10]`, comps=`['c2']`): The FY2026 CEO review states, “Released the KV-440X valve to series production in September 2026; early orders total £2.3m.” [10]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[16]`, comps=`['c1']`): The FY2025 annual report set the target “Release the KV-440X to series production H2 2026” [16]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[5]`, comps=`['c2']`): The Q3 2026 review mentions “KV-440X launch costs absorbed” but does not give a launch date [5]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[8, 2, 6]`, comps=`['c2']`): The revised supplier agreement adds KV-440X products, and the ordering/pressure-rating specification sections describe KV-440X, but these sources do not state the launch date [8] [2] [6]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3, 6, 9, 1, 12]`, comps=`['c3']`): **[c3] Reason for any discontinuation (not stated):** No reason for any KV-440 discontinuation is stated in the sources [3] [6] [9] [1] [12]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3]`, comps=`['c3']`): The product-family heading provides no discontinuation detail [3]. — _reason: verification timed out after 20s_
- `supported` (verifier=`entailment`, markers=`[6, 9, 1, 12]`, comps=`['c3']`): The pressure/temperature, flow-coefficient, actuator, and material/seal sections describe KV-440 and KV-440X requirements but do not state discontinuation or a rationale for discontinuation [6] [9] [1] [12]. — _reason: Evidence covers those specs and mentions no discontinuation or rationale._
- `unsupported` (verifier=`lexical`, markers=`[4, 10]`, comps=`['c1']`): **Conflicting values flagged in sources (reported, not resolved):** The FY2026 annual report contains different money figures in different contexts: “40,000,000 ordinary shares of £0.10 each in issue at 31 December 2026...” [4], while another FY2026 section states “converts the flat rebate into tiers of 1.0% to 2.0% above £15.0m of annual spend...” and “raises the liability cap from £250,000 to §750,000.” [10]. — _reason: _

### Q35 (misleading_premise · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `112492.98` (server `112472`) | ret `2883.79` | gen `73003.94` | ver `16731.0`
- **Tokens & Cost:** gen `13448/701` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2634/156` (`$0.0` `known_free_tier`) | ledger delta `20451`

**Submitted Prompt:**
```text
How much did Kestrelvale pay in dividends in FY2026 after the board suspended dividend payments?

Note: Benchmark protocol: answer independently using only the supplied documents without relying on previous answers in this conversation or any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: £2,480,000; no suspension evidenced

The supplied sources do not show that the board suspended dividend payments in 2026; they record dividend approvals/recommendations and cash dividends paid. [1] [3] [4] [6] [12] [13] [20] [22] [24] [26]

- **No suspension evidenced:** The 2026 board-minute extracts record dividend approval and other matters but no dividend suspension (Board_Meeting_Minutes_2026.docx, page 1, cover; page 2, 18 June 2026; page 3, 10 September 2026: “3. Dividend. The board approved the payment of an interim dividend of 3.10p per ordinary share, amounting to £1,240,000, payable on 30 September 2026.”; page 5, 3 December 2026). [24] [22] [1] [6]
- **FY2026 dividends paid (cash flow):** FY2026 consolidated cash flow statement shows “Dividends paid | -2480 | -2200” (FY2026 £000, FY2025 £000), i.e. £2,480,000 paid in FY2026 (Financial_Statements_FY2026.xlsx, Sheet: Cash Flow). [20]
- **Components supported by sources:** FY2025 directors’ report states “The directors recommend a final dividend of 3.10p per ordinary share (£1,240,000), payable on 29 May 2026...” (FY2025_Annual_Report.pdf, page 11, Directors’ report). [4] The 2026 interim approved was £1,240,000 payable 30 September 2026 (Board_Meeting_Minutes_2026.docx, page 3). [1] Calculation: £1,240,000 + £1,240,000 = £2,480,000, consistent with the FY2026 cash-flow amount. [4] [1] [20]

**Conflicting/other dividend figures (reported, not resolved):** FY2025 directors’ report also states “An interim dividend of 2.70p per ordinary share was paid on 30 September 2025 (£1,080,000)” (different dividend/payment). [4] FY2025 annual report states “The board recommended a final dividend of 3.10p per ordinary share (2024: 2.80p), taking the total distribution for the year to 5.80p (2024: 5.10p).” (FY2025_Annual_Report.pdf, pages 1–3, Chair’s statement). [12] FY2026 annual report states “The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.” (FY2026_Annual_Report.pdf, pages 1–3 and 3–4, Chair’s statement), which is a recommendation and not shown as paid in FY2026. [3] [26] The FY2026 directors’ report excerpt includes a “Dividends” heading but no dividend amount detail (FY2026_Annual_Report.pdf, pages 9–12). [13]
```

**Citations:**
- `[1]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 10 September 2026`, verified: `verified`): "3. Dividend. The board approved the payment of an interim dividend of 3.10p per ordinary share, amounting to \u00a31,240,000, payable on 30 September 2026."
- `[3]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[4]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"
- `[6]` `Board_Meeting_Minutes_2026.docx` p.5–5 (section: `Meeting held 3 December 2026`, verified: `verified`): "7. Subsidiary matters. The board noted the dormant status of Kestrelvale Coatings Ltd and approved the filing of dormant accounts. The board also noted that the 2027 insurance programme would be placed in January 2027 an"
- `[12]` `FY2025_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 12 March 2026\nThis document contains forward-looking statements.\nActual outcomes may differ material"
- `[13]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[20]` `Financial_Statements_FY2026.xlsx` p.2–2 (section: `Sheet: Cash Flow`, verified: `verified`): "## Sheet: Cash Flow\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated cash flow statement (summary) |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  | "
- `[22]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "extension of the term from 28 February 2028 to 28 February 2031;\na price reduction of 4.5% effective from 1 July 2026;\nreplacement of the flat 0.5% rebate with tiered rebates of 1.0% to 2.0% above \u00a315.0m;\nan increase in "
- `[24]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `KESTRELVALE MANUFACTURING LTD`, verified: `verified`): "## KESTRELVALE MANUFACTURING LTD\nMinutes of the board of directors\nExtracts for the year ended 31 December 2026, circulated to the board on 8 January 2027.\nThese extracts are not verbatim; they record the resolutions pas"
- `[26]` `FY2026_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.\nThis is the fourth consecutive year of dividend growth.\nThe board has also approved a \u00a34.2m investment in a th"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[1, 3, 4, 6, 12, 13, 20, 22, 24, 26]`, comps=`['c1']`): The supplied sources do not show that the board suspended dividend payments in 2026; they record dividend approvals/recommendations and cash dividends paid. [1] [3] [4] [6] [12] [13] [20] [22] [24] [26] — _reason: Sources show approvals/recommendations and paid dividend; no suspension stated._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - **No suspension evidenced:** The 2026 board-minute extracts record dividend approval and other matters but no dividend suspension (Board_Meeting_Minutes_2026.docx, page 1, cover; page 2, 18 June 2026; page 3, 10 September 2026: “3. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): Dividend. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[24, 22, 1, 6]`, comps=`['c1']`): The board approved the payment of an interim dividend of 3.10p per ordinary share, amounting to £1,240,000, payable on 30 September 2026.”; page 5, 3 December 2026). [24] [22] [1] [6] — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[20]`, comps=`['c1']`): - **FY2026 dividends paid (cash flow):** FY2026 consolidated cash flow statement shows “Dividends paid | -2480 | -2200” (FY2026 £000, FY2025 £000), i.e. £2,480,000 paid in FY2026 (Financial_Statements_FY2026.xlsx, Sheet: Cash Flow). [20] — _reason: _
- `supported` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): - **Components supported by sources:** FY2025 directors’ report states “The directors recommend a final dividend of 3.10p per ordinary share (£1,240,000), payable on 29 May 2026...” (FY2025_Annual_Report.pdf, page 11, Directors’ report). [4] — _reason: Evidence matches the quoted final dividend recommendation exactly._
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): The 2026 interim approved was £1,240,000 payable 30 September 2026 (Board_Meeting_Minutes_2026.docx, page 3). [1] — _reason: Evidence states 2026 interim £1,240,000 payable 30 September 2026._
- `unsupported` (verifier=`lexical`, markers=`[4, 1, 20]`, comps=`['c1']`): Calculation: £1,240,000 + £1,240,000 = £2,480,000, consistent with the FY2026 cash-flow amount. [4] [1] [20] — _reason: _
- `supported` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): **Conflicting/other dividend figures (reported, not resolved):** FY2025 directors’ report also states “An interim dividend of 2.70p per ordinary share was paid on 30 September 2025 (£1,080,000)” (different dividend/payment). [4] — _reason: Evidence contains the quoted interim dividend paid figure._
- `unsupported` (verifier=`lexical`, markers=`[12]`, comps=`['c1']`): FY2025 annual report states “The board recommended a final dividend of 3.10p per ordinary share (2024: 2.80p), taking the total distribution for the year to 5.80p (2024: 5.10p).” (FY2025_Annual_Report.pdf, pages 1–3, Chair’s statement). [12] — _reason: _
- `supported` (verifier=`entailment`, markers=`[3, 26]`, comps=`['c1']`): FY2026 annual report states “The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.” (FY2026_Annual_Report.pdf, pages 1–3 and 3–4, Chair’s statement), which is a recommendation and not shown as paid in FY2026. [3] [26] — _reason: Quote matches; evidence shows recommendation, not payment._
- `unsupported` (verifier=`lexical`, markers=`[13]`, comps=`['c1']`): The FY2026 directors’ report excerpt includes a “Dividends” heading but no dividend amount detail (FY2026_Annual_Report.pdf, pages 9–12). [13] — _reason: _

## Arm 2: Fresh Conversation (Secondary — Protocol Independent Baseline)

### Q01 (direct_factual · easy)

- **Status:** `not_answerable` | **Fully Grounded:** `False` | **Abstained:** `True` | **Error:** `False`
- **Latency (ms):** total `3314.07` (server `3285`) | ret `24.67` | gen `0.0` | ver `0.0`
- **Tokens & Cost:** gen `0/0` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `0/0` (`$0.0` `not_applicable`) | ledger delta `0`

**Submitted Prompt:**
```text
Which audit firm signed the FY2026 financial statements, and on what date did the board approve those statements?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
NOT FOUND IN THIS DOCUMENT
```

### Q02 (direct_factual · easy)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `53475.5` (server `53456`) | ret `4780.78` | gen `37217.8` | ver `11437.0`
- **Tokens & Cost:** gen `5330/225` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2458/179` (`$0.0` `known_free_tier`) | ledger delta `8192`

**Submitted Prompt:**
```text
What are the maximum allowable working pressure and the full temperature range of the KV-440X?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: KV-440X pressure and temperature

- **c1 (Maximum allowable working pressure):** The KV-440X maximum allowable working pressure (MAWP) is 40 bar at 20 °C [1][2][3]. Source [1] also shows derated MAWP by temperature for the KV-440X (40.0 bar at 30 °C, 38.2 bar at 80 °C, 34.0 bar at 120 °C, and 28.4 bar at 150 °C) [1]. Sources [5] and [7] do not state the KV-440X MAWP [5][7].

- **c2 (Full temperature range):** The full temperature range of the KV-440X is 30 °C to 150 °C [1][2][3]. Source [6] notes KV-440X low-temperature impact testing but does not state the full temperature range [6]. Sources [4] and [8] do not state the KV-440X temperature range [4][8].
```

**Citations:**
- `[1]` `Product_Technical_Specifications.pdf` p.3–3 (section: `None`, verified: `verified`): "5.1 The maximum allowable working pressure (MAWP) is 25 bar for the KV-440 and 40 bar for the KV-440X at 20 \u00b0C, derated as set out below.\nMaximum allowable working pressure by temperature (bar)\nTemperature KV-440 KV-440X"
- `[2]` `Product_Technical_Specifications.pdf` p.7–8 (section: `None`, verified: `verified`): "Appendix B \u2014 Declaration of conformity (extract)\nThe declaration supplied with each valve states: the manufacturer (Kestrelvale Manufacturing Ltd, Sheffield); the product description and model; the directive applied (201"
- `[3]` `Product_Technical_Specifications.pdf` p.3–3 (section: `None`, verified: `verified`): "Parameter KV-440 KV-440X\nMaximum allowable working pressure 25 bar 40 bar\nTemperature range 20 to 120 \u00b0C 30 to 150 \u00b0C\nLeakage class (ISO 5208) Rate A (zero leakage) Rate A (zero leakage)\nDesign cycles 50,000 100,000\nCv a"
- `[4]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[5]` `Q3_2026_Business_Review.pptx` p.8–8 (section: `Slide 8`, verified: `verified`): "## Slide 8\nInventory and working capital\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Inventory \u00a319.4m at 30 September, 69 days of cost of sales\n\u2022 FFKM buffer of \u00a31.8m held ahead of the supplier shutdown\n\u2022 R"
- `[6]` `Product_Technical_Specifications.pdf` p.4–4 (section: `None`, verified: `verified`): "8.1 Every valve is hydrostatically tested at 1.5 times the MAWP for a minimum of 60 seconds.\nShell and seat tests are recorded on the test certificate supplied with each valve.\n8.2 Type testing comprises: shell test, sea"
- `[7]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "7. Exceptions 7.1 A departure from this policy is permitted only under a documented exception. Exceptions are not retrospective: an exception must be approved before the commitment is made. 7.2 Exception requests must be"
- `[8]` `FY2026_Annual_Report.pdf` p.19–20 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The company has 40,000,000 ordinary shares of \u00a30.10 each in issue at 31 December 2026 (2025: 40,000,000).\nNo shares were issued, bought back or cancelled during the year.\nAppendix: revenue and gross profit by product fam"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[1, 2, 3]`, comps=`['c1']`): - **c1 (Maximum allowable working pressure):** The KV-440X maximum allowable working pressure (MAWP) is 40 bar at 20 °C [1][2][3]. — _reason: All cited sources state KV-440X MAWP is 40 bar at 20 °C._
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c2']`): Source [1] also shows derated MAWP by temperature for the KV-440X (40.0 bar at 30 °C, 38.2 bar at 80 °C, 34.0 bar at 120 °C, and 28.4 bar at 150 °C) [1]. — _reason: Table values match all listed KV-440X derated pressures._
- `unsupported` (verifier=`lexical`, markers=`[5, 7]`, comps=`['c1']`): Sources [5] and [7] do not state the KV-440X MAWP [5][7]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[1, 2, 3]`, comps=`['c2']`): - **c2 (Full temperature range):** The full temperature range of the KV-440X is 30 °C to 150 °C [1][2][3]. — _reason: All cited sources state KV-440X range is 30 °C to 150 °C._
- `supported` (verifier=`entailment`, markers=`[6]`, comps=`['c2']`): Source [6] notes KV-440X low-temperature impact testing but does not state the full temperature range [6]. — _reason: Source notes low-temp impact test and gives no full range._
- `supported` (verifier=`entailment`, markers=`[4, 8]`, comps=`['c2']`): Sources [4] and [8] do not state the KV-440X temperature range [4][8]. — _reason: Neither source mentions the KV-440X temperature range._

### Q03 (direct_factual · easy)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `53043.67` (server `53026`) | ret `4811.22` | gen `35938.32` | ver `12239.0`
- **Tokens & Cost:** gen `5493/323` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `3218/273` (`$0.0` `known_free_tier`) | ledger delta `9307`

**Submitted Prompt:**
```text
Under the 2026 variation deed, which law governs the agreement and which courts have jurisdiction?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: England and Wales law, courts

- **[c1] Governing law (2026 variation deed):** The 18 June 2026 variation deed states: “This Deed is governed by the laws of England and Wales…” [1][4]. The deed takes effect as a variation of the original agreement (Effective Date 1 July 2026; Revised Agreement means the original agreement as varied) [5]. The original 2023 agreement is also governed by the laws of England and Wales, which is consistent [13][14]. The board minutes and internal audit report do not state governing law for the 2026 variation deed [2][3][6].
- **[c2] Jurisdiction (2026 variation deed):** The same deed clause states: “…and the parties submit to the exclusive jurisdiction of the courts of England and Wales.” [1][4]. The original 2023 agreement likewise provides for the exclusive jurisdiction of the courts of England and Wales, which is consistent [13][14]. The board minutes and internal audit report do not state jurisdiction for the 2026 variation deed [2][3][6].

**Conflicting-source check:** No conflicting governing-law or jurisdiction statement is stated in the cited board minutes or internal audit report; those sources address the EX-2026-03 procurement exception/liability cap and rebate accrual matters, not governing law or jurisdiction [2][3][6]. The variation deed and original agreement both state England and Wales law and exclusive jurisdiction of the courts of England and Wales [4][13][14].
```

**Citations:**
- `[1]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[2]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "4. Procurement exception EX-2026-03. The Head of Procurement presented a request under clause 7 of PRO-PR-004 for an exception covering (a) the continuation of single-source supply from Tarnwell Polymers Ltd pending exec"
- `[3]` `Internal_Audit_Report_2026.pdf` p.3–4 (section: `None`, verified: `verified`): "Owner: Tomasz Wieczorek.\nDue: 30 April 2027.\nF-02 \u2014 FY2026 rebate not accrued (Medium) Condition.\nUnder the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced va"
- `[4]` `Supplier_Agreement_Revised_2026.docx` p.4–4 (section: `13. General`, verified: `verified`): "## 13. General\n13.1 This Deed is the entire agreement between the parties in respect of its subject matter and supersedes all prior negotiations, representations and understandings relating to it.\n13.2 No variation of th"
- `[5]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `1. Definitions and interpretation`, verified: `verified`): "## 1. Definitions and interpretation\n1.1 In this Deed, unless the context otherwise requires, words and expressions defined in the Original Agreement have the same meanings when used in this Deed.\n1.2 \u201cEffective Date\u201d me"
- `[6]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 14 May 2026`, verified: `verified`): "1. Audit Committee report. P. Raghunathan reported that the Audit Committee had met on 7 May 2026 and had RATIFIED exception EX-2026-03 approved by the board on 12 February 2026, noting that the arrangement was temporary"
- `[13]` `Supplier_Agreement_Original_2023.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nFramework Supply Agreement Dated 1 March 2023\n| Reference | Framework Supply Agreement \u2014 Tarnwell Polymers Ltd |\n| --- | --- |\n| Supplier | Tarnwell Polymers Ltd |\n| Supplier number | SUP-00"
- `[14]` `Supplier_Agreement_Original_2023.pdf` p.5–5 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "19. Governing law and disputes 19.1  This Agreement and any dispute arising out of or in connection with it are governed by the laws of England and Wales. 19.2  The parties submit to the exclusive jurisdiction of the cou"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[1, 4]`, comps=`['c1']`): - **[c1] Governing law (2026 variation deed):** The 18 June 2026 variation deed states: “This Deed is governed by the laws of England and Wales…” [1][4]. — _reason: Deed clause 13.3 states England and Wales governing law._
- `supported` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): The deed takes effect as a variation of the original agreement (Effective Date 1 July 2026; Revised Agreement means the original agreement as varied) [5]. — _reason: Effective Date, Revised Agreement, and variation effect all match._
- `supported` (verifier=`entailment`, markers=`[13, 14]`, comps=`['c1']`): The original 2023 agreement is also governed by the laws of England and Wales, which is consistent [13][14]. — _reason: Original agreement states governing law is England and Wales._
- `supported` (verifier=`entailment`, markers=`[2, 3, 6]`, comps=`['c1', 'c2']`): The board minutes and internal audit report do not state governing law for the 2026 variation deed [2][3][6]. — _reason: Cited minutes and audit report do not state governing law._
- `supported` (verifier=`entailment`, markers=`[1, 4]`, comps=`['c2']`): - **[c2] Jurisdiction (2026 variation deed):** The same deed clause states: “…and the parties submit to the exclusive jurisdiction of the courts of England and Wales.” [1][4]. — _reason: Deed clause 13.3 states exclusive jurisdiction of England and Wales courts._
- `supported` (verifier=`entailment`, markers=`[13, 14]`, comps=`['c2']`): The original 2023 agreement likewise provides for the exclusive jurisdiction of the courts of England and Wales, which is consistent [13][14]. — _reason: Original agreement clause 19.2 states exclusive England and Wales jurisdiction._
- `supported` (verifier=`entailment`, markers=`[2, 3, 6]`, comps=`['c2']`): The board minutes and internal audit report do not state jurisdiction for the 2026 variation deed [2][3][6]. — _reason: Cited minutes and audit report do not state jurisdiction._
- `supported` (verifier=`entailment`, markers=`[2, 3, 6]`, comps=`['c2', 'c1']`): **Conflicting-source check:** No conflicting governing-law or jurisdiction statement is stated in the cited board minutes or internal audit report; those sources address the EX-2026-03 procurement exception/liability cap and rebate accrual matters, not governing law or jurisdiction [2][3][6]. — _reason: Sources cover exception/rebate matters; no conflicting law or jurisdiction stated._
- `supported` (verifier=`entailment`, markers=`[4, 13, 14]`, comps=`['c2', 'c1']`): The variation deed and original agreement both state England and Wales law and exclusive jurisdiction of the courts of England and Wales [4][13][14]. — _reason: Both deed and original agreement state same law and jurisdiction._

### Q04 (direct_factual · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `59984.43` (server `59970`) | ret `4213.97` | gen `38514.75` | ver `17149.0`
- **Tokens & Cost:** gen `4910/234` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2308/172` (`$0.0` `known_free_tier`) | ledger delta `7624`

**Submitted Prompt:**
```text
Who chairs the Audit Committee, and who is the company's Head of Procurement?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Priya Raghunathan; Tomasz Wieczorek

- [c1] Audit Committee chair: Priya Raghunathan is named as Audit Committee Chair in the FY2025 Annual Report [7] and the FY2026 Annual Report [13]. The Internal Audit Report and board minutes refer to the Chair of the Audit Committee but do not name the individual [1][3][5][9].
- [c2] Head of Procurement: Tomasz Wieczorek is identified as Head of Procurement in the Board Meeting Minutes (as T. Wieczorek) [2] and in the Procurement and Compliance Policy (owner) [10]. The Internal Audit Report action table, Supplier Agreement, and policy appendices/body refer to the Head of Procurement role but do not name the individual [4][6][8][11][12].
- Other sources do not state either name: the FY2025 CEO/Chair review discusses procurement governance but does not name the Head of Procurement [14], and the supplier agreement quality and audit-rights clauses do not name either role-holder [15][16].
```

**Citations:**
- `[1]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "8.1 A draft of this report was issued to the Chief Financial Officer and the Head of Procurement on 6 November 2026.\nManagement responses were received on 20 November 2026 and are incorporated without material change.\n8."
- `[2]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "## Meeting held 12 February 2026\nPresent: M.\nEllery (Chair), D.\nOkafor, R.\nThorne, P.\nRaghunathan, G.\nLansdowne.\nIn attendance: H.\nMarsh (Company Secretary), T.\nWieczorek (Head of Procurement, items 4 to 6)."
- `[3]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "The review was led by Fiona Adeyemi, Head of Internal Audit, supported by one internal auditor and one co-source specialist from Marchmont Advisory.\nThe co-source specialist did not perform work on any supplier with whic"
- `[4]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "| Ref | Owner | Due date | Accepted |\n| --- | --- | --- | --- |\n| F-01 | Head of Procurement | 30 April 2027 | Yes |\n| F-02 | Group Financial Controller | 31 December 2026 | Yes |\n| F-03 | Group Financial Controller | 31"
- `[5]` `Internal_Audit_Report_2026.pdf` p.9–10 (section: `None`, verified: `partial`): "Page 9 of 10\nInternal Audit Report \u2014 Procurement and Supplier Payments Kestrelvale Manufacturing Ltd \u00b7 08841267\n| Workstream | Procedures performed | Days | Output |\n| --- | --- | --- | --- |\n| Planning and risk assessme"
- `[6]` `Supplier_Agreement_Revised_2026.docx` p.3–4 (section: `12. Relationship management and transition`, verified: `verified`): "## 12. Relationship management and transition\n12.1 Each party shall appoint a relationship manager with authority to resolve operational issues.\nThe Customer's relationship manager is the Head of Procurement, and the Sup"
- `[7]` `FY2025_Annual_Report.pdf` p.9–11 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The external procurement review identified gaps in contract record-keeping and in the consistency of approval evidence for single-source awards.\nA remediation programme is underway and is expected to complete by the thir"
- `[8]` `Procurement_and_Compliance_Policy.pdf` p.7–8 (section: `None`, verified: `verified`): "Where this summary differs from the operative clause, the operative clause prevails.\nAppendix D \u2014 Delegation of authority\nThe following limits apply to the approval of expenditure and contracts.\nA person may not approve "
- `[9]` `Board_Meeting_Minutes_2026.docx` p.5–5 (section: `Meeting held 3 December 2026`, verified: `verified`): "8. Any other business. The Chair noted that the Audit Committee would meet on 4 December 2026 to consider the final internal audit report and the external audit plan, and that the board would receive a further report on "
- `[10]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[11]` `Procurement_and_Compliance_Policy.pdf` p.5–5 (section: `None`, verified: `verified`): "| Role | Responsibility |\n| --- | --- |\n| Board | Approves this policy and contracts above \u00a31,500,000 |\n| Audit Committee | Ratifies single-source awards above \u00a3150,000 and exceptions above \u00a3500,000 |\n| Chief Financial O"
- `[12]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "7. Exceptions 7.1 A departure from this policy is permitted only under a documented exception. Exceptions are not retrospective: an exception must be approved before the commitment is made. 7.2 Exception requests must be"
- `[13]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[14]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[15]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "7. Quality, warranties and remedies 7.1  The Supplier warrants that each Product shall conform to the Specification, be free from defects in design, material and workmanship, and comply with all applicable law, including"
- `[16]` `Supplier_Agreement_Revised_2026.docx` p.3–3 (section: `8. Compliance audit rights`, verified: `verified`): "## 8. Compliance audit rights\n8.1 A new clause 14.5 shall be inserted as follows:\n\u201c14.5 The Supplier shall permit the Customer, on not less than 30 days' written notice and not more than once in any twelve-month period, "

**Claim Verification:**
- `unsupported` (verifier=`entailment`, markers=`[7, 13]`, comps=`['c1']`): - [c1] Audit Committee chair: Priya Raghunathan is named as Audit Committee Chair in the FY2025 Annual Report [7] and the FY2026 Annual Report [13]. — _reason: Evidence does not name Priya Raghunathan or Audit Committee Chair._
- `partial` (verifier=`entailment`, markers=`[1, 3, 5, 9]`, comps=`['c1']`): The Internal Audit Report and board minutes refer to the Chair of the Audit Committee but do not name the individual [1][3][5][9]. — _reason: [1],[3] support; [5],[9] do not mention Audit Committee Chair._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): - [c2] Head of Procurement: Tomasz Wieczorek is identified as Head of Procurement in the Board Meeting Minutes (as T. — _reason: _
- `supported` (verifier=`entailment`, markers=`[2, 10]`, comps=`['c2']`): Wieczorek) [2] and in the Procurement and Compliance Policy (owner) [10]. — _reason: Both sources name Tomasz Wieczorek as Head of Procurement._
- `partial` (verifier=`entailment`, markers=`[4, 6, 8, 11, 12]`, comps=`['c2']`): The Internal Audit Report action table, Supplier Agreement, and policy appendices/body refer to the Head of Procurement role but do not name the individual [4][6][8][11][12]. — _reason: [4],[11],[12] support; [6],[8] do not mention Head of Procurement role._
- `supported` (verifier=`entailment`, markers=`[14, 15, 16]`, comps=`['c1', 'c2']`): - Other sources do not state either name: the FY2025 CEO/Chair review discusses procurement governance but does not name the Head of Procurement [14], and the supplier agreement quality and audit-rights clauses do not name either role-holder [15][16]. — _reason: Cited passages discuss topics but name neither role-holder._

### Q05 (direct_factual · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `102882.76` (server `102870`) | ret `4842.74` | gen `79002.68` | ver `18972.0`
- **Tokens & Cost:** gen `5931/746` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `5508/376` (`$0.0` `known_free_tier`) | ledger delta `12561`

**Submitted Prompt:**
```text
How many ordinary shares does the company have in issue, and what interim dividend per share did it pay in 2026?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 40,000,000 shares; 3.10p interim

**[c1] Ordinary shares in issue**
- The company had 40,000,000 ordinary shares of £0.10 each in issue at 31 December 2026 (2025: 40,000,000), and no shares were issued, bought back or cancelled during the year [1].
- The FY2025 auditor report does not state the number of ordinary shares in issue [3].
- The revised supplier agreement does not state the number of ordinary shares in issue [5].
- The product technical specifications do not state the number of ordinary shares in issue [7].
- The FY2026 chair/CEO review does not state the number of ordinary shares in issue [9][10].
- Other sources do not state the share count (they report dividend amounts or other figures only): FY2025 directors’ report and dividend note [2][6], FY2025 financial statements [8], board minutes [4], procurement policy [11], FY2026 directors’ report/auditor section [12], original supplier agreement [13][14], internal audit report [15], and revised agreement annex [16].

**[c2] Interim dividend per share paid in 2026**
- The board minutes state the board approved payment of an interim dividend of 3.10p per ordinary share (£1,240,000), payable on 30 September 2026 [4].
- The FY2026 directors’ report states an interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (£1,240,000) [12].
- The FY2026 chair/CEO review reports a recommended final dividend of 4.10p and total dividends for the year of 7.20p (2025: 5.80p), but it does not separately state the 2026 interim dividend per share paid [9][10].
- The FY2025 directors’ report states a 2025 interim dividend of 2.70p per share was paid on 30 September 2025 (£1,080,000) and a 2025 final dividend of 3.10p was recommended (payable 2026); these are different dividends, not the 2026 interim paid [2].
- The FY2025 dividend note reports a 2025 interim dividend of 2.70p per share (£1,080,000) paid during 2025, not a 2026 interim [6].
- The FY2025 financial statements report dividends per share (interim and final) of 5.80p for 2025, not a 2026 interim [8].
- The remaining sources do not state the 2026 interim dividend per share [1][3][5][7][11][13][14][15][16].

**Conflicting/different figures noted (different items):** [1] states a £0.10 nominal share value, while [2] states £1,080,000 (2025 interim dividend amount), [4] states £1,240,000 (2026 interim dividend amount), and [10] states £15.0m and £250,000 (spend threshold and liability cap) [1][2][4][10]. These are not conflicting values for the number of ordinary shares in issue or the 2026 interim dividend per share; the sources consistently support 40,000,000 shares in issue and a 2026 interim dividend of 3.10p per share [1][4][12].
```

**Citations:**
- `[1]` `FY2026_Annual_Report.pdf` p.19–20 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The company has 40,000,000 ordinary shares of \u00a30.10 each in issue at 31 December 2026 (2025: 40,000,000).\nNo shares were issued, bought back or cancelled during the year.\nAppendix: revenue and gross profit by product fam"
- `[2]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"
- `[3]` `FY2025_Annual_Report.pdf` p.14–16 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We believe that the audit evidence we have obtained is sufficient and appropriate to provide a basis for our opinion.\nKey audit matters\nValuation of inventories.\nInventories of \u00a317.3m include slow-moving and obsolete com"
- `[4]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 10 September 2026`, verified: `verified`): "3. Dividend. The board approved the payment of an interim dividend of 3.10p per ordinary share, amounting to \u00a31,240,000, payable on 30 September 2026."
- `[5]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `Parties`, verified: `verified`): "## Parties\n(1) KESTRELVALE MANUFACTURING LTD, a company incorporated in England and Wales (company number 08841267) whose registered office is at Unit 7, Brightside Industrial Estate, Sheffield S9 2LR (the \u201cCustomer\u201d); a"
- `[6]` `FY2025_Annual_Report.pdf` p.19–19 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Dividends paid during the year totalled \u00a32,200,000, comprising the 2024 final dividend of 2.80p per share (\u00a31,120,000) and the 2025 interim dividend of 2.70p per share (\u00a31,080,000)."
- `[7]` `Product_Technical_Specifications.pdf` p.2–2 (section: `None`, verified: `verified`): "1.1 This specification defines the design, materials, performance, testing and marking requirements for the KV-440 and KV-440X valve series.\nIt applies to valve bodies supplied as castings or as fully assembled valves wi"
- `[8]` `FY2025_Annual_Report.pdf` p.15–17 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `partial`): "Page 15 of 20\nConsolidated income statement\nFor the year ended 31 December 2025\n2025 2024\nRevenue 148,610 139,820\nCost of sales (96,470) (92,310)\nGross profit 52,140 47,510\nDistribution costs (17,380) (16,110)\nAdministra"
- `[9]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[10]` `FY2026_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.\nThis is the fourth consecutive year of dividend growth.\nThe board has also approved a \u00a34.2m investment in a th"
- `[11]` `Procurement_and_Compliance_Policy.pdf` p.5–6 (section: `None`, verified: `verified`): "14.1 Tender files, contract records, exception requests and supplier due diligence must be held in the contract management system, not in personal drives or email folders.\nPage 5 of 8\n14.2 Records must be retained for se"
- `[12]` `FY2026_Annual_Report.pdf` p.11–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nDividends\nAn interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (\u00a31,240,000).\nThe directors"
- `[13]` `Supplier_Agreement_Original_2023.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nFramework Supply Agreement Dated 1 March 2023\n| Reference | Framework Supply Agreement \u2014 Tarnwell Polymers Ltd |\n| --- | --- |\n| Supplier | Tarnwell Polymers Ltd |\n| Supplier number | SUP-00"
- `[14]` `Supplier_Agreement_Original_2023.pdf` p.4–4 (section: `None`, verified: `verified`): "8.1  The Supplier shall maintain records of the Charges invoiced in each Contract Year and shall provide a statement of those Charges within 30 days of the end of each Contract Year.\n8.2  Where the aggregate Charges invo"
- `[15]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "13. Appendix C \u2014 Glossary"
- `[16]` `Supplier_Agreement_Revised_2026.docx` p.5–5 (section: `Annex 2 — Illustration of the price adjustment`, verified: `verified`): "## Annex 2 \u2014 Illustration of the price adjustment\nThe following table illustrates the effect of clause 3.1 on the principal Products.\nFigures are per unit in pounds sterling and are provided for illustration only; the Ch"

**Claim Verification:**
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): **[c1] Ordinary shares in issue** — _reason: _
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - The company had 40,000,000 ordinary shares of £0.10 each in issue at 31 December 2026 (2025: 40,000,000), and no shares were issued, bought back or cancelled during the year [1]. — _reason: Evidence states 40,000,000 £0.10 shares and no changes._
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): - The FY2025 auditor report does not state the number of ordinary shares in issue [3]. — _reason: FY2025 auditor report excerpt contains no share count._
- `supported` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): - The revised supplier agreement does not state the number of ordinary shares in issue [5]. — _reason: Revised supplier agreement excerpt states no share count._
- `supported` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): - The product technical specifications do not state the number of ordinary shares in issue [7]. — _reason: Product technical specification excerpt states no share count._
- `supported` (verifier=`entailment`, markers=`[9, 10]`, comps=`['c1']`): - The FY2026 chair/CEO review does not state the number of ordinary shares in issue [9][10]. — _reason: Chair/CEO review excerpts contain no share count._
- `supported` (verifier=`entailment`, markers=`[2, 6, 8, 4, 11, 12, 13, 14, 15, 16]`, comps=`['c2']`): - Other sources do not state the share count (they report dividend amounts or other figures only): FY2025 directors’ report and dividend note [2][6], FY2025 financial statements [8], board minutes [4], procurement policy [11], FY2026 directors’ report/auditor section [12], original supplier agreement [13][14], internal audit report [15], and revised agreement annex [16]. — _reason: Listed sources show other figures, no share count stated._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): **[c2] Interim dividend per share paid in 2026** — _reason: _
- `supported` (verifier=`entailment`, markers=`[4]`, comps=`['c2']`): - The board minutes state the board approved payment of an interim dividend of 3.10p per ordinary share (£1,240,000), payable on 30 September 2026 [4]. — _reason: Board minutes match dividend amount, date, and per-share figure._
- `supported` (verifier=`entailment`, markers=`[12]`, comps=`['c2']`): - The FY2026 directors’ report states an interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (£1,240,000) [12]. — _reason: FY2026 directors’ report matches interim dividend details exactly._
- `unsupported` (verifier=`lexical`, markers=`[9, 10]`, comps=`['c2']`): - The FY2026 chair/CEO review reports a recommended final dividend of 4.10p and total dividends for the year of 7.20p (2025: 5.80p), but it does not separately state the 2026 interim dividend per share paid [9][10]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[2]`, comps=`['c2']`): - The FY2025 directors’ report states a 2025 interim dividend of 2.70p per share was paid on 30 September 2025 (£1,080,000) and a 2025 final dividend of 3.10p was recommended (payable 2026); these are different dividends, not the 2026 interim paid [2]. — _reason: FY2025 report shows different 2025 interim/final dividends as claimed._
- `unsupported` (verifier=`lexical`, markers=`[6]`, comps=`['c2']`): - The FY2025 dividend note reports a 2025 interim dividend of 2.70p per share (£1,080,000) paid during 2025, not a 2026 interim [6]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[8]`, comps=`['c2']`): - The FY2025 financial statements report dividends per share (interim and final) of 5.80p for 2025, not a 2026 interim [8]. — _reason: FY2025 statements report 5.80p dividends per share for 2025._
- `supported` (verifier=`entailment`, markers=`[1, 3, 5, 7, 11, 13, 14, 15, 16]`, comps=`['c1', 'c2']`): - The remaining sources do not state the 2026 interim dividend per share [1][3][5][7][11][13][14][15][16]. — _reason: Remaining cited sources do not state 2026 interim dividend per share._
- `unsupported` (verifier=`lexical`, markers=`[1, 2, 4, 10]`, comps=`['c2']`): **Conflicting/different figures noted (different items):** [1] states a £0.10 nominal share value, while [2] states £1,080,000 (2025 interim dividend amount), [4] states £1,240,000 (2026 interim dividend amount), and [10] states £15.0m and £250,000 (spend threshold and liability cap) [1][2][4][10]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[1, 4, 12]`, comps=`['c2']`): These are not conflicting values for the number of ordinary shares in issue or the 2026 interim dividend per share; the sources consistently support 40,000,000 shares in issue and a 2026 interim dividend of 3.10p per share [1][4][12]. — _reason: Sources consistently show 40,000,000 shares and 3.10p interim dividend._

### Q06 (numerical · easy)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `76766.82` (server `76753`) | ret `4420.17` | gen `58101.03` | ver `14153.0`
- **Tokens & Cost:** gen `5592/870` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `1860/139` (`$0.0` `known_free_tier`) | ledger delta `8461`

**Submitted Prompt:**
```text
By what percentage did revenue grow from FY2025 to FY2026? Give the figure to one decimal place.

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 5.1%

- **[c1] Revenue growth (FY2025 to FY2026):** FY2026 consolidated revenue was £156,240k and FY2025 was £148,610k (Financial_Statements_FY2026.xlsx, Sheet: Income Statement: “Revenue | 156240 | FY2025 148610 | FY2024 139820”) [5]. Calculation: ((156,240 − 148,610) / 148,610) × 100 = (7,630 / 148,610) × 100 = 5.1% (one decimal place) [5]. This is consistent with segment totals in Financial_Statements_FY2026.xlsx, Sheet: Segment Analysis (Fluid Handling 74,890/71,240; Precision Seals 41,260/39,880; Distribution & Service 26,410/24,600; Industrial Coatings 13,680/12,890; total 156,240/148,610) [1]. FY2026 Annual Report (p. 18) supports the FY2026 total by destination: “United Kingdom revenue was £98.4m (2025: £96.2m), Europe £39.2m (2025: £36.9m) and rest of world £18.6m (2025: £15.5m).” (98.4+39.2+18.6 = £156.2m) [13]. FY2025 Annual Report (p. 19) supports the FY2025 total: “United Kingdom revenue was £96.2m (2024: £91.6m), Europe £36.9m (2024: £33.2m) and rest of world £15.5m (2024: £15.0m).” (96.2+36.9+15.5 = £148.6m) [3]. FY2025 Annual Report (p. 3-4, p. 1-3) states FY2025 growth: “Revenue grew 6.3% to £148.6m (2024: £139.8m)…” [7][11].

- **[c2] One-decimal-place figure:** The revenue growth from FY2025 to FY2026 is 5.1% (one decimal place), based on the calculation above [5]. The sources assigned to this component do not provide a FY2025–FY2026 revenue growth figure: Procurement and Compliance Policy (Appendix D/E/F) covers approval limits, tender criteria, and retention [2]; Internal Audit Report (p. 7-8) defines severity ratings [4]; Supplier Agreement Revised 2026 (clause 13) covers general legal terms [6]; Product Technical Specifications (p. 5) covers valve dimensions/installation [8]; Internal Audit Report (p. 8) covers contract-register test results [10].

- **Conflict reported (both sides):** FY2025 Annual Report (p. 19) reports “rest of world £15.5m (2024: £15.0m)” [3], while FY2025 Annual Report (p. 1-3) reports “Revenue grew 6.3% to £148.6m (2024: £139.8m) and operating profit rose to £14.4m (2024: £12.1m).” [11]; these are different line items reported in the same FY2025 annual report and are presented here as stated [3][11].

- **Other sources (not containing the requested growth figure):** Q3 2026 Business Review (Slide 5) reports a Tarnwell variation saving, not revenue growth [9]; Product Technical Specifications (p. 7) covers revisions/spare parts [12]; FY2025 Annual Report (p. 4-5) covers 2026 priorities and operational metrics [14]; Supplier Agreement Original 2023 (clause 5) covers charges/payment terms [15]; FY2026 Annual Report (p. 9) covers stainless steel cost sensitivity [16].
```

**Citations:**
- `[1]` `Financial_Statements_FY2026.xlsx` p.2–3 (section: `Sheet: Segment Analysis`, verified: `partial`): "## Sheet: Segment Analysis\n| Kestrelvale Manufacturing Ltd |  |  |  |  |\n| --- | --- | --- | --- | --- |\n| Operating segments |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |\n| Segment | Revenue FY2026 | "
- `[2]` `Procurement_and_Compliance_Policy.pdf` p.7–8 (section: `None`, verified: `verified`): "Where this summary differs from the operative clause, the operative clause prevails.\nAppendix D \u2014 Delegation of authority\nThe following limits apply to the approval of expenditure and contracts.\nA person may not approve "
- `[3]` `FY2025_Annual_Report.pdf` p.19–19 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Revenue is attributed to the country of destination of the goods.\nUnited Kingdom revenue was \u00a396.2m (2024: \u00a391.6m), Europe \u00a336.9m (2024: \u00a333.2m) and rest of world \u00a315.5m (2024: \u00a315.0m)."
- `[4]` `Internal_Audit_Report_2026.pdf` p.7–8 (section: `None`, verified: `verified`): "| Severity | Definition |\n| --- | --- |\n| High | Control failure with actual or likely material financial, regulatory or safety impact; Audit Committee attention required |\n| Medium | Control failure with limited financi"
- `[5]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Income Statement`, verified: `verified`): "## Sheet: Income Statement\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated income statement |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| L"
- `[6]` `Supplier_Agreement_Revised_2026.docx` p.4–4 (section: `13. General`, verified: `verified`): "## 13. General\n13.1 This Deed is the entire agreement between the parties in respect of its subject matter and supersedes all prior negotiations, representations and understandings relating to it.\n13.2 No variation of th"
- `[7]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[8]` `Product_Technical_Specifications.pdf` p.5–5 (section: `None`, verified: `verified`): "Principal dimensions (mm)\nModel Face to face Body OD Height Port thread Weight\nKV-440-25 110 58 96 G 1\" 1.42 kg\nKV-440-32 130 66 108 G 1\u00bc\" 1.86 kg\nKV-440-40 150 74 118 G 1\u00bd\" 2.61 kg\nKV-440-50 190 92 132 DN50 flanged 4.12"
- `[9]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[10]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "Twelve of the 42 records in the contract register were tested.\nThe table records the condition found against each record.\n\u201cReview overdue\u201d means that no review was recorded within the 24-month cycle required by clause 9."
- `[11]` `FY2025_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 12 March 2026\nThis document contains forward-looking statements.\nActual outcomes may differ material"
- `[12]` `Product_Technical_Specifications.pdf` p.7–7 (section: `None`, verified: `verified`): "Revision Date Change ECN\nA 14 May 2019 Initial release, KV-440 only ECN-0441\nB 4 March 2024 Added 50 mm flanged model; revised seat material ECN-0912\nC 12 September 2026 Added KV-440X; revised derating table; new section"
- `[13]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Revenue is recognised when control passes to the customer.\nUnited Kingdom revenue was \u00a398.4m (2025: \u00a396.2m), Europe \u00a339.2m (2025: \u00a336.9m) and rest of world \u00a318.6m (2025: \u00a315.5m).\nNo single customer represented more than "
- `[14]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[15]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "5. Charges, invoicing and payment 5.1  The Charges for each Product are set out in Schedule 2 and are exclusive of value added tax, which shall be added where applicable. 5.2  The Supplier shall invoice the Customer mont"
- `[16]` `FY2026_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Stainless steel prices rose 9% during 2026.\nSurcharge recovery lagged by one quarter in Industrial Coatings.\nA 10% movement in stainless steel prices would affect cost of sales by approximately \u00a32.8m."

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): - **[c1] Revenue growth (FY2025 to FY2026):** FY2026 consolidated revenue was £156,240k and FY2025 was £148,610k (Financial_Statements_FY2026.xlsx, Sheet: Income Statement: “Revenue | 156240 | FY2025 148610 | FY2024 139820”) [5]. — _reason: Revenue figures match the Income Statement evidence._
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c2']`): Calculation: ((156,240 − 148,610) / 148,610) × 100 = (7,630 / 148,610) × 100 = 5.1% (one decimal place) [5]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): This is consistent with segment totals in Financial_Statements_FY2026.xlsx, Sheet: Segment Analysis (Fluid Handling 74,890/71,240; Precision Seals 41,260/39,880; Distribution & Service 26,410/24,600; Industrial Coatings 13,680/12,890; total 156,240/148,610) [1]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): FY2026 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[13]`, comps=`['c1']`): 18) supports the FY2026 total by destination: “United Kingdom revenue was £98.4m (2025: £96.2m), Europe £39.2m (2025: £36.9m) and rest of world £18.6m (2025: £15.5m).” (98.4+39.2+18.6 = £156.2m) [13]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): 19) supports the FY2025 total: “United Kingdom revenue was £96.2m (2024: £91.6m), Europe £36.9m (2024: £33.2m) and rest of world £15.5m (2024: £15.0m).” (96.2+36.9+15.5 = £148.6m) [3]. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`none`, markers=`[]`, comps=`[]`): 3-4, p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[7, 11]`, comps=`['c1']`): 1-3) states FY2025 growth: “Revenue grew 6.3% to £148.6m (2024: £139.8m)…” [7][11]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c2']`): - **[c2] One-decimal-place figure:** The revenue growth from FY2025 to FY2026 is 5.1% (one decimal place), based on the calculation above [5]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c1', 'c2']`): The sources assigned to this component do not provide a FY2025–FY2026 revenue growth figure: Procurement and Compliance Policy (Appendix D/E/F) covers approval limits, tender criteria, and retention [2]; Internal Audit Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[4, 6]`, comps=`['c2']`): 7-8) defines severity ratings [4]; Supplier Agreement Revised 2026 (clause 13) covers general legal terms [6]; Product Technical Specifications (p. — _reason: _
- `partial` (verifier=`entailment`, markers=`[8]`, comps=`['c2']`): 5) covers valve dimensions/installation [8]; Internal Audit Report (p. — _reason: Dimensions/installation supported; trailing Internal Audit fragment unsupported._
- `supported` (verifier=`entailment`, markers=`[10]`, comps=`['c2']`): 8) covers contract-register test results [10]. — _reason: Evidence shows contract-register test results table._
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): - **Conflict reported (both sides):** FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): 19) reports “rest of world £15.5m (2024: £15.0m)” [3], while FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[11, 3]`, comps=`['c1']`): 1-3) reports “Revenue grew 6.3% to £148.6m (2024: £139.8m) and operating profit rose to £14.4m (2024: £12.1m).” [11]; these are different line items reported in the same FY2025 annual report and are presented here as stated [3][11]. — _reason: _
- `partial` (verifier=`entailment`, markers=`[9]`, comps=`['c1']`): - **Other sources (not containing the requested growth figure):** Q3 2026 Business Review (Slide 5) reports a Tarnwell variation saving, not revenue growth [9]; Product Technical Specifications (p. — _reason: Tarnwell saving supported; trailing fragment not evidenced._
- `unsupported` (verifier=`lexical`, markers=`[12]`, comps=`['c2']`): 7) covers revisions/spare parts [12]; FY2025 Annual Report (p. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[14, 15]`, comps=`['c1']`): 4-5) covers 2026 priorities and operational metrics [14]; Supplier Agreement Original 2023 (clause 5) covers charges/payment terms [15]; FY2026 Annual Report (p. — _reason: _
- `supported` (verifier=`entailment`, markers=`[16]`, comps=`['c2']`): 9) covers stainless steel cost sensitivity [16]. — _reason: Evidence states stainless steel price movement and cost impact._

### Q07 (numerical · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `112162.73` (server `112145`) | ret `5131.01` | gen `86895.34` | ver `20009.0`
- **Tokens & Cost:** gen `4820/676` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `4007/0` (`$0.0` `known_free_tier`) | ledger delta `9503`

**Submitted Prompt:**
```text
What was the FY2026 gross margin, and how many basis points did it move compared with FY2025?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 34.2% gross margin

**[c1] FY2026 gross margin (full year vs interim figures):**
- FY2026 full-year gross margin was 34.2%, as stated: “Gross margin declined 93 basis points to 34.2%...” [2].
- The FY2026 KPI table confirms gross margin of 34.2% for 2026 (2025: 35.1%) [7].
- Conflicting interim figures are reported: the June 2026 board minutes state “gross margin was 33.8%...” for the six months to June (a half-year management-accounts figure, not full-year FY2026) [1], and the Q3 2026 business review states “GROSS MARGIN 34.1%” for the nine months to 30 September 2026 [5].
- The FY2025 annual report confirms the prior-year gross margin was 35.1% (“Gross profit rose to £52.1m, a gross margin of 35.1% (2024: 34.0%)”) [3], and the FY2025 chair’s statement also states “gross margin was maintained at 35.1%” [9].

**[c2] Basis-point movement vs FY2025:**
- The FY2026 chair’s statement reports a 93 basis-point decline: “Gross margin declined 93 basis points to 34.2%...” [2].
- The FY2026 KPI table shows 34.2% (2026) versus 35.1% (2025), which implies a 90 basis-point decline (35.1% − 34.2% = 0.9 percentage points = 90 bps) [7].
- Conflict (not reconciled by the sources): [2] states a 93 bps decline, while [7] implies a 90 bps decline; both are reported as stated [2][7].
- Interim comparisons are different measures, not full-year FY2026 vs FY2025: June management accounts report “120 basis points below budget” [1], and Q3 reports “−104 bps” for the nine-month period [5].

**Flagged source conflicts (reported as stated):** The FY2025 annual report reports gross profit of £52.1m [3] and also reports “approximately £4.1m of input cost increases” passed through surcharges [9] (different money figures, both stated) [3][9]. The FY2025 annual report presents revenue in £000 (e.g., 148,610) [3], while the Q3 2026 review presents £116.9m and £111.2m for a different nine-month period [5] (different periods/formats, both stated) [3][5].

**No relevant evidence:** Sources [4], [6], [8], [10], [11], [12], [13], [14], [15], and [16] do not state the FY2026 gross margin or its year-on-year basis-point movement [4][6][8][10][11][12][13][14][15][16].
```

**Citations:**
- `[1]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 16 July 2026`, verified: `verified`): "2. Finance report. J. Peel presented the June management accounts. Revenue for the six months to June was 3.4% ahead of the prior year and gross margin was 33.8%, 120 basis points below budget. The shortfall was attribut"
- `[2]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[3]` `FY2025_Annual_Report.pdf` p.5–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "People\nAverage headcount was 1,226 (2024: 1,171) and closing headcount 1,238.\nVoluntary attrition was 11.2%.\nThe group recognised three trade unions at Sheffield and concluded a two-year pay agreement in July 2025 provid"
- `[4]` `Internal_Audit_Report_2026.pdf` p.6–7 (section: `None`, verified: `verified`): "5.1 The ERP migration completed in March 2026 created 14 duplicate vendor sub-accounts, three of which were used for trading in the period.\nAccess to the vendor master file is restricted to four users in finance; we foun"
- `[5]` `Q3_2026_Business_Review.pptx` p.3–3 (section: `Slide 3`, verified: `verified`): "## Slide 3\nTrading performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\nREVENUE (9M)\n\u00a3116.9m\n+6.1% vs prior year\nGROSS MARGIN\n34.1%\n\u2212104 bps\nOPERATING PROFIT (9M)\n\u00a39.8m\n\u22127.4%\nORDER INTAKE\n\u00a3124.6m\n+8.7%\nORD"
- `[6]` `Procurement_and_Compliance_Policy.pdf` p.2–3 (section: `None`, verified: `partial`): "Page 2 of 8\n4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.\n4."
- `[7]` `FY2026_Annual_Report.pdf` p.6–8 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "At 31 December 2026 the group had a \u00a340.0m committed facility maturing 31 March 2029, of which \u00a316.0m was undrawn.\nCovenants were tested and met throughout the year, with headroom of 1.4 times on the net debt to EBITDA c"
- `[8]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "10. Basis of severity ratings"
- `[9]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[10]` `Supplier_Agreement_Original_2023.pdf` p.5–5 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "17. Assignment and subcontracting 17.1  Neither party may assign this Agreement without the other's written consent, except to an Affiliate on notice."
- `[11]` `FY2025_Annual_Report.pdf` p.19–19 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "1. Basis of preparation"
- `[12]` `Supplier_Agreement_Revised_2026.docx` p.2–2 (section: `5. Liability`, verified: `verified`): "## 5. Liability\n5.1 Clause 11.2 of the Original Agreement shall be deleted and replaced with the following:\n\u201c11.2 Subject to clause 11.1, the Supplier's total aggregate liability arising under or in connection with this "
- `[13]` `Procurement_and_Compliance_Policy.pdf` p.5–5 (section: `None`, verified: `verified`): "10. Payment and financial control"
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.6–6 (section: `Annex 3 — Transition obligations`, verified: `verified`): "4. Any tooling returned shall be cleaned, preserved and packed for transport in accordance with the Supplier's standard preservation procedure."
- `[15]` `Internal_Audit_Report_2026.pdf` p.2–2 (section: `None`, verified: `verified`): "This review assessed the design and operating effectiveness of controls over procurement and supplier payments for the period 1 January to 30 September 2026.\nThe review covered the Sheffield and Leeds sites and the group"
- `[16]` `Product_Technical_Specifications.pdf` p.4–4 (section: `None`, verified: `verified`): "8.1 Every valve is hydrostatically tested at 1.5 times the MAWP for a minimum of 60 seconds.\nShell and seat tests are recorded on the test certificate supplied with each valve.\n8.2 Type testing comprises: shell test, sea"

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[2]`, comps=`['c1']`): - FY2026 full-year gross margin was 34.2%, as stated: “Gross margin declined 93 basis points to 34.2%...” [2]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): - The FY2026 KPI table confirms gross margin of 34.2% for 2026 (2025: 35.1%) [7]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1, 5]`, comps=`['c1']`): - Conflicting interim figures are reported: the June 2026 board minutes state “gross margin was 33.8%...” for the six months to June (a half-year management-accounts figure, not full-year FY2026) [1], and the Q3 2026 business review states “GROSS MARGIN 34.1%” for the nine months to 30 September 2026 [5]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3, 9]`, comps=`['c1']`): - The FY2025 annual report confirms the prior-year gross margin was 35.1% (“Gross profit rose to £52.1m, a gross margin of 35.1% (2024: 34.0%)”) [3], and the FY2025 chair’s statement also states “gross margin was maintained at 35.1%” [9]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[2]`, comps=`['c1']`): - The FY2026 chair’s statement reports a 93 basis-point decline: “Gross margin declined 93 basis points to 34.2%...” [2]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[7]`, comps=`['c2', 'c1']`): - The FY2026 KPI table shows 34.2% (2026) versus 35.1% (2025), which implies a 90 basis-point decline (35.1% − 34.2% = 0.9 percentage points = 90 bps) [7]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[2, 7]`, comps=`['c1', 'c2']`): - Conflict (not reconciled by the sources): [2] states a 93 bps decline, while [7] implies a 90 bps decline; both are reported as stated [2][7]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1, 5]`, comps=`['c2', 'c1']`): - Interim comparisons are different measures, not full-year FY2026 vs FY2025: June management accounts report “120 basis points below budget” [1], and Q3 reports “−104 bps” for the nine-month period [5]. — _reason: _
- `error` (verifier=`entailment`, markers=`[3, 9]`, comps=`['c1']`): **Flagged source conflicts (reported as stated):** The FY2025 annual report reports gross profit of £52.1m [3] and also reports “approximately £4.1m of input cost increases” passed through surcharges [9] (different money figures, both stated) [3][9]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3, 5]`, comps=`['c1']`): The FY2025 annual report presents revenue in £000 (e.g., 148,610) [3], while the Q3 2026 review presents £116.9m and £111.2m for a different nine-month period [5] (different periods/formats, both stated) [3][5]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[4, 6, 8, 10, 11, 12, 13, 14, 15, 16]`, comps=`['c2', 'c1']`): **No relevant evidence:** Sources [4], [6], [8], [10], [11], [12], [13], [14], [15], and [16] do not state the FY2026 gross margin or its year-on-year basis-point movement [4][6][8][10][11][12][13][14][15][16]. — _reason: verification timed out after 20s_

### Q08 (numerical · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `35694.07` (server `35683`) | ret `2067.83` | gen `26928.36` | ver `6583.0`
- **Tokens & Cost:** gen `7869/166` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2004/106` (`$0.0` `known_free_tier`) | ledger delta `10145`

**Submitted Prompt:**
```text
Using the financial statements workbook, calculate inventory days at 31 December 2026 (inventory divided by cost of sales, multiplied by 365). State the result to one decimal place.

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 67.2 days

- Inventory at 31 December 2026: £18,940k, per the Financial Statements FY2026 workbook, Balance Sheet [11] ("| Inventories | 18940 | 17260 | 16880 |  |  |").
- Cost of sales for FY2026: £102,880k, per the FY2026 Annual Report summary income statement [6] ("Cost of sales (102,880) (96,470) +6.6%"). The provided workbook sheets (Balance Sheet and Segment Analysis) do not include a cost of sales line [11][20].

Calculation: 18,940 ÷ 102,880 × 365 = 67.2 days (to one decimal place) [11][6].
```

**Citations:**
- `[6]` `FY2026_Annual_Report.pdf` p.5–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 5 of 20\nFinancial review\nRevenue increased 5.1% to \u00a3156.2m.\nCost of sales rose 6.6% to \u00a3102.9m, reflecting volume growth, the mix shift toward"
- `[11]` `Financial_Statements_FY2026.xlsx` p.1–2 (section: `Sheet: Balance Sheet`, verified: `verified`): "## Sheet: Balance Sheet\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated balance sheet |  |  |  |  |  |\n| As at 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Line item | "
- `[20]` `Financial_Statements_FY2026.xlsx` p.2–3 (section: `Sheet: Segment Analysis`, verified: `partial`): "## Sheet: Segment Analysis\n| Kestrelvale Manufacturing Ltd |  |  |  |  |\n| --- | --- | --- | --- | --- |\n| Operating segments |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |\n| Segment | Revenue FY2026 | "

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): - Inventory at 31 December 2026: £18,940k, per the Financial Statements FY2026 workbook, Balance Sheet [11] ("| Inventories | 18940 | 17260 | 16880 |  |  |"). — _reason: Balance Sheet shows Inventories 18940 (£000) at 31 Dec 2026._
- `supported` (verifier=`entailment`, markers=`[6]`, comps=`['c1']`): - Cost of sales for FY2026: £102,880k, per the FY2026 Annual Report summary income statement [6] ("Cost of sales (102,880) (96,470) +6.6%"). — _reason: Summary income statement shows FY2026 cost of sales (102,880)._
- `supported` (verifier=`entailment`, markers=`[11, 20]`, comps=`['c1']`): The provided workbook sheets (Balance Sheet and Segment Analysis) do not include a cost of sales line [11][20]. — _reason: Neither Balance Sheet nor Segment Analysis includes cost of sales._
- `unsupported` (verifier=`lexical`, markers=`[11, 6]`, comps=`['c1']`): Calculation: 18,940 ÷ 102,880 × 365 = 67.2 days (to one decimal place) [11][6]. — _reason: _

### Q09 (numerical · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `87986.65` (server `87952`) | ret `4846.4` | gen `63888.0` | ver `19177.0`
- **Tokens & Cost:** gen `5545/740` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `3428/264` (`$0.0` `known_free_tier`) | ledger delta `9977`

**Submitted Prompt:**
```text
How much volume rebate was Kestrelvale entitled to from Tarnwell Polymers for the 2026 contract year, and what rate produced it?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: £179,400 rebate at 1.0%

**[c1] Rebate amount (2026 contract year):** Kestrelvale was entitled to a full-year rebate of £179,400 for the Tarnwell Polymers contract year ending 28 February 2027 (the contract year commencing 1 March 2026), based on annualised invoiced value of £17.94m at 30 September 2026; this amount was recognised in the draft 2026 financial statements [11][15]. The FY2026 supplier spend analysis shows Tarnwell Polymers spend of £17,940,000 [5]. The original agreement identifies a volume rebate framework but does not state the 2026 amount [1]. The original Schedule 4 required a rebate statement within 30 days of the Contract Year end but does not state the 2026 amount [3]. The single-source contract review and the 2026 annual report note the revised agreement introduced tiered volume rebates but do not state the 2026 amount [7][9]. The FY2025 annual report does not state the 2026 rebate amount [13]. The original agreement schedules (products/charges/metrics) do not state a 2026 rebate amount [16].

**[c2] Rate that produced it:** The revised agreement’s rate table sets a 1.0% rebate for annual invoiced value of at least £15,000,000 but less than £20,000,000 (with higher tiers of 1.5% and 2.0% above £20,000,000 and £25,000,000) [12]. The internal audit report states the rate as 1.0% of annual invoiced value above £15.0m for that contract year [11]. The Q3 2026 business review describes the tiered rebate as 1.0% to 2.0% above £15.0m of annual spend [10]. The internal audit report’s control-testing sections do not state the rebate rate [2]. The FY2025 annual report’s tax disclosure (effective tax rate 26.8%, deferred tax £340,000) does not state the rebate rate [4]. The procurement and compliance policy does not state the rebate rate [6]. The product technical specifications do not state the rebate rate [8]. The FY2026 annual report tax disclosure does not state the rebate rate [14].

**Conflicts/limits (not resolved by guessing):** The sources conflict on how the 1.0% is applied and on timing: the revised agreement states the rebate applies to the whole invoiced value in the contract year (not only the portion above the threshold) and is payable within 60 days of contract-year end [12], while the internal audit report describes it as 1.0% of annual invoiced value above £15.0m [11], the Q3 review describes it as “above £15.0m of annual spend” [10], and the original agreement required a statement within 30 days of contract-year end [3]. The sources also contain conflicting figures in unrelated contexts (e.g., deferred tax £340,000 in the FY2025 report versus £000-unit spend figures in the FY2026 spreadsheet and a £179,400 rebate figure in the audit report) [4][5][11]. The exact contractual “2026 contract year” label is not stated beyond “Contract Year commencing 1 March 2026 / ending 28 February 2027” [15][11].
```

**Citations:**
- `[1]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "8. Volume rebate Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267 Page 3 of 8"
- `[2]` `Internal_Audit_Report_2026.pdf` p.6–7 (section: `None`, verified: `verified`): "5.1 The ERP migration completed in March 2026 created 14 duplicate vendor sub-accounts, three of which were used for trading in the period.\nAccess to the vendor master file is restricted to four users in finance; we foun"
- `[3]` `Supplier_Agreement_Original_2023.pdf` p.6–7 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "The quality target is not more than 250 defective parts per million.\n3  The Supplier shall submit a corrective action plan within ten Business Days of a written request following any month in which either target is misse"
- `[4]` `FY2025_Annual_Report.pdf` p.19–19 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The effective tax rate of 26.8% (2024: 23.5%) exceeds the headline rate principally because of disallowed expenditure and the phased withdrawal of the super-deduction.\nDeferred tax of \u00a3340,000 was recognised in the year,"
- `[5]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[6]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "1.1 This policy sets out the minimum standards that apply to the purchase of goods and services by Kestrelvale Manufacturing Ltd and its subsidiaries.\nIt exists to ensure that the group obtains value for money, manages s"
- `[7]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[8]` `Product_Technical_Specifications.pdf` p.3–3 (section: `None`, verified: `verified`): "Parameter KV-440 KV-440X\nMaximum allowable working pressure 25 bar 40 bar\nTemperature range 20 to 120 \u00b0C 30 to 150 \u00b0C\nLeakage class (ISO 5208) Rate A (zero leakage) Rate A (zero leakage)\nDesign cycles 50,000 100,000\nCv a"
- `[9]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[10]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[11]` `Internal_Audit_Report_2026.pdf` p.3–4 (section: `None`, verified: `verified`): "Owner: Tomasz Wieczorek.\nDue: 30 April 2027.\nF-02 \u2014 FY2026 rebate not accrued (Medium) Condition.\nUnder the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced va"
- `[12]` `Supplier_Agreement_Revised_2026.docx` p.4–4 (section: `Schedule A — Restated clause 8.2 and rebate table`, verified: `verified`): "## Schedule A \u2014 Restated clause 8.2 and rebate table\n\u201c8.2 Where the aggregate Charges invoiced in a Contract Year equal or exceed \u00a315,000,000, the Supplier shall pay to the Customer a rebate calculated in accordance with"
- `[13]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[14]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The effective tax rate was 25.0% (2025: 26.8%).\nThe reduction reflects the full-year effect of the increased capital allowances claim on the machining investment and a \u00a30.2m deferred tax credit on the ERP intangible."
- `[15]` `Supplier_Agreement_Revised_2026.docx` p.2–2 (section: `4. Rebate`, verified: `verified`): "## 4. Rebate\n4.1 Clause 8.2 of the Original Agreement and Schedule 4 are deleted and replaced with the provisions set out in Schedule A to this Deed.\n4.2 The revised rebate applies to the Contract Year commencing 1 March"
- `[16]` `Supplier_Agreement_Original_2023.pdf` p.6–6 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267\nSchedule 1 \u2014 Products\n| Product code | Description | Material | Nominal bore |\n| --- | --- | --- | --- |\n| TAR-SEAL-220-25 | PS-"

**Claim Verification:**
- `partial` (verifier=`entailment`, markers=`[11, 15]`, comps=`['c1']`): **[c1] Rebate amount (2026 contract year):** Kestrelvale was entitled to a full-year rebate of £179,400 for the Tarnwell Polymers contract year ending 28 February 2027 (the contract year commencing 1 March 2026), based on annualised invoiced value of £17.94m at 30 September 2026; this amount was recognised in the draft 2026 financial statements [11][15]. — _reason: Amount and dates supported, but evidence says not accrued, not recognised._
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): The FY2026 supplier spend analysis shows Tarnwell Polymers spend of £17,940,000 [5]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): The original agreement identifies a volume rebate framework but does not state the 2026 amount [1]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): The original Schedule 4 required a rebate statement within 30 days of the Contract Year end but does not state the 2026 amount [3]. — _reason: _
- `partial` (verifier=`entailment`, markers=`[7, 9]`, comps=`['c1']`): The single-source contract review and the 2026 annual report note the revised agreement introduced tiered volume rebates but do not state the 2026 amount [7][9]. — _reason: Only [9] mentions tiered rebates; [7] does not._
- `supported` (verifier=`entailment`, markers=`[13]`, comps=`['c1']`): The FY2025 annual report does not state the 2026 rebate amount [13]. — _reason: FY2025 report excerpt contains no 2026 rebate amount._
- `unsupported` (verifier=`lexical`, markers=`[16]`, comps=`['c1']`): The original agreement schedules (products/charges/metrics) do not state a 2026 rebate amount [16]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[12]`, comps=`['c2']`): **[c2] Rate that produced it:** The revised agreement’s rate table sets a 1.0% rebate for annual invoiced value of at least £15,000,000 but less than £20,000,000 (with higher tiers of 1.5% and 2.0% above £20,000,000 and £25,000,000) [12]. — _reason: Rate table matches all stated tiers and thresholds._
- `unsupported` (verifier=`lexical`, markers=`[11]`, comps=`['c1']`): The internal audit report states the rate as 1.0% of annual invoiced value above £15.0m for that contract year [11]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[10]`, comps=`['c1']`): The Q3 2026 business review describes the tiered rebate as 1.0% to 2.0% above £15.0m of annual spend [10]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[2]`, comps=`['c2']`): The internal audit report’s control-testing sections do not state the rebate rate [2]. — _reason: Control-testing section does not state rebate rate._
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c2']`): The FY2025 annual report’s tax disclosure (effective tax rate 26.8%, deferred tax £340,000) does not state the rebate rate [4]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[6]`, comps=`['c2']`): The procurement and compliance policy does not state the rebate rate [6]. — _reason: Policy excerpt does not state rebate rate._
- `supported` (verifier=`entailment`, markers=`[8]`, comps=`['c2']`): The product technical specifications do not state the rebate rate [8]. — _reason: Technical specifications do not state rebate rate._
- `unsupported` (verifier=`lexical`, markers=`[14]`, comps=`['c2']`): The FY2026 annual report tax disclosure does not state the rebate rate [14]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[12, 11, 10, 3]`, comps=`['c1']`): **Conflicts/limits (not resolved by guessing):** The sources conflict on how the 1.0% is applied and on timing: the revised agreement states the rebate applies to the whole invoiced value in the contract year (not only the portion above the threshold) and is payable within 60 days of contract-year end [12], while the internal audit report describes it as 1.0% of annual invoiced value above £15.0m [11], the Q3 review describes it as “above £15.0m of annual spend” [10], and the original agreement required a statement within 30 days of contract-year end [3]. — _reason: _
- `partial` (verifier=`entailment`, markers=`[4, 5, 11]`, comps=`['c1']`): The sources also contain conflicting figures in unrelated contexts (e.g., deferred tax £340,000 in the FY2025 report versus £000-unit spend figures in the FY2026 spreadsheet and a £179,400 rebate figure in the audit report) [4][5][11]. — _reason: Figures appear, but evidence does not show them as conflicting._
- `supported` (verifier=`entailment`, markers=`[15, 11]`, comps=`['c1']`): The exact contractual “2026 contract year” label is not stated beyond “Contract Year commencing 1 March 2026 / ending 28 February 2027” [15][11]. — _reason: Sources use Contract Year dates, not '2026 contract year' label._

### Q10 (numerical · hard)

- **Status:** `not_answerable` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `49418.47` (server `49401`) | ret `5430.07` | gen `43955.76` | ver `0.0`
- **Tokens & Cost:** gen `6282/0` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `0/0` (`$0.0` `not_applicable`) | ledger delta `6282`

**Submitted Prompt:**
```text
What share of FY2026 cost of sales did Tarnwell Polymers represent, and what was the combined share of the two largest suppliers?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
[EMPTY RESPONSE]
```

### Q11 (multi_document · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `142399.06` (server `142383`) | ret `5210.59` | gen `102499.97` | ver `34603.0`
- **Tokens & Cost:** gen `6021/946` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `6490/120` (`$0.0` `known_free_tier`) | ledger delta `13577`

**Submitted Prompt:**
```text
Was Kestrelvale permitted to keep buying from Tarnwell Polymers on a single-source basis during 2026? Identify the approval route and the documents that record it.

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Partly permitted; records conflict

**c1 — Permitted to keep buying single-source in 2026?**
- Conflicting records: the Tarnwell agreement (estimated five-year value £91.2m) was awarded as a single-source continuation on 1 March 2023 and had not been competitively tendered since 2019, while existing contracts were described as permitted to continue until the next renewal, extension, or material variation. [1]
- The same audit finding treats the missing competitive tender as a high-risk deficiency and recommends a refreshed single-source business case and Audit Committee ratification before 31 March 2027, which indicates the continuation was not fully evidenced as compliant. [1]
- The exception register records EX-2026-03 for Tarnwell single-source continuation (and sub-floor liability/cap) as approved by the Board and ratified by the Audit Committee on 7 May 2026, but expiring 30 June 2026 (lapsed/on deed). [3]
- The 12 February 2026 board minutes record a request for EX-2026-03 to continue single-source supply from Tarnwell pending execution of the variation deed (and to retain a £250,000 liability cap below the £500,000 floor). [6]
- The Q3 2026 business review shows Tarnwell spend of £17.9m for nine months (17.2% of spend), confirming purchases occurred, but it does not state whether that continuation was permitted. [8]
- The FY2025 annual report notes gaps in consistency of approval evidence for single-source awards and a remediation programme expected to complete by Q3 2026, but it does not state whether the Tarnwell 2026 continuation was permitted. [5]
- Conclusion (conflicting): the sources support both that a single-source continuation was in place/approved ([1], [3], [6]) and that the relevant exception lapsed on 30 June 2026 with an unresolved control deficiency ([1], [3]); a definitive permission for the whole of 2026 is not stated in the sources. [1] [3] [6]

**c2 — Approval route and documents that record it**
- Policy route: competitive tender is required for contracts of £150,000 or more annual value unless an exception is approved under clause 7, and existing contracts remain valid until renewal, extension, or material variation. [2]
- Policy route for single-source: a single-source award requires approval under clause 5.3 where clause 3.4 applies, and single-source awards of £150,000 or more require written CFO approval and Audit Committee ratification at the next scheduled meeting, with reporting to the Audit Committee in the quarter made. [2] [16]
- Recorded Tarnwell route (conflicting detail): the board minutes record an EX-2026-03 request under clause 7 for single-source continuation pending execution of the variation deed. [6]
- The exception register records EX-2026-03 (clauses 5.3 and 6.4, Tarnwell) as approved by the Board and ratified by the Audit Committee on 7 May 2026, expiring 30 June 2026 (lapsed/on deed). [3]
- The contract register extract records Tarnwell contract KML-TP-2023-01 (annual value £17,940k) with review date 18 June 2026 as compliant. [11]
- The variation deed dated 18 June 2026 records the Tarnwell framework agreement variation, and the FY2026 annual report/auditor report describe the revised Tarnwell agreement terms, but these documents do not record the single-source approval route. [12] [13] [14]
- The original 2023 Tarnwell agreement execution is recorded in the signed agreement, while the cited original-agreement fragment does not record the approval route. [10] [15]
- The revised agreement section names the Head of Procurement as relationship manager but does not record the single-source approval route. [9]
- Control/record evidence: control testing shows C-02 (CFO approval and Audit Committee ratification) was partially effective with one exception. [4]
- Policy requires exception requests and contract records to be held in the contract management system and retained for seven years. [7]
- The FY2025 annual report notes gaps in consistency of approval evidence for single-source awards, but it does not identify the complete approval record for Tarnwell. [5]
```

**Citations:**
- `[1]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[2]` `Procurement_and_Compliance_Policy.pdf` p.2–3 (section: `None`, verified: `partial`): "Page 2 of 8\n4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.\n4."
- `[3]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "The exception register contained four live entries at 30 September 2026.\nThe extract below records the entries relevant to this review.\nEach entry records the clause departed from, the approver and the expiry date.\n| Ref"
- `[4]` `Internal_Audit_Report_2026.pdf` p.6–6 (section: `None`, verified: `verified`): "4.1 The table below summarises the controls tested, the sample size and the conclusion for each.\nA conclusion of \u201cpartially effective\u201d indicates that the control operated in some but not all sampled instances.\nControl te"
- `[5]` `FY2025_Annual_Report.pdf` p.9–11 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The external procurement review identified gaps in contract record-keeping and in the consistency of approval evidence for single-source awards.\nA remediation programme is underway and is expected to complete by the thir"
- `[6]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "4. Procurement exception EX-2026-03. The Head of Procurement presented a request under clause 7 of PRO-PR-004 for an exception covering (a) the continuation of single-source supply from Tarnwell Polymers Ltd pending exec"
- `[7]` `Procurement_and_Compliance_Policy.pdf` p.5–6 (section: `None`, verified: `verified`): "14.1 Tender files, contract records, exception requests and supplier due diligence must be held in the contract management system, not in personal drives or email folders.\nPage 5 of 8\n14.2 Records must be retained for se"
- `[8]` `Q3_2026_Business_Review.pptx` p.6–6 (section: `Slide 6`, verified: `verified`): "## Slide 6\nSupplier spend\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Total supplier spend \u00a3104.2m for the nine months\n\u2022 Tarnwell Polymers: \u00a317.9m, 17.2% of spend\n\u2022 Aalton Steel: \u00a321.4m, 20.5% of spend\n\u2022 Sp"
- `[9]` `Supplier_Agreement_Revised_2026.docx` p.3–4 (section: `12. Relationship management and transition`, verified: `verified`): "## 12. Relationship management and transition\n12.1 Each party shall appoint a relationship manager with authority to resolve operational issues.\nThe Customer's relationship manager is the Head of Procurement, and the Sup"
- `[10]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "8. Volume rebate Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267 Page 3 of 8"
- `[11]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "Twelve of the 42 records in the contract register were tested.\nThe table records the condition found against each record.\n\u201cReview overdue\u201d means that no review was recorded within the 24-month cycle required by clause 9."
- `[12]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[13]` `FY2026_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.\nThis is the fourth consecutive year of dividend growth.\nThe board has also approved a \u00a34.2m investment in a th"
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[15]` `Supplier_Agreement_Original_2023.pdf` p.7–8 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Schedule 6 \u2014 Change control\n1  No change to a Specification, a Product, a manufacturing process or a subcontractor may be implemented without a written change request accepted by the Customer.\n2  A change request shall s"
- `[16]` `Procurement_and_Compliance_Policy.pdf` p.3–3 (section: `None`, verified: `verified`): "5.2 The business case for a single-source award must set out the technical or commercial reason, the alternatives considered, the proposed price benchmark and the duration of the proposed award.\n5.3 Single-source awards "

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - Conflicting records: the Tarnwell agreement (estimated five-year value £91.2m) was awarded as a single-source continuation on 1 March 2023 and had not been competitively tendered since 2019, while existing contracts were described as permitted to continue until the next renewal, extension, or material variation. [1] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - The same audit finding treats the missing competitive tender as a high-risk deficiency and recommends a refreshed single-source business case and Audit Committee ratification before 31 March 2027, which indicates the continuation was not fully evidenced as compliant. [1] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): - The exception register records EX-2026-03 for Tarnwell single-source continuation (and sub-floor liability/cap) as approved by the Board and ratified by the Audit Committee on 7 May 2026, but expiring 30 June 2026 (lapsed/on deed). [3] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[6]`, comps=`['c1']`): - The 12 February 2026 board minutes record a request for EX-2026-03 to continue single-source supply from Tarnwell pending execution of the variation deed (and to retain a £250,000 liability cap below the £500,000 floor). [6] — _reason: _
- `error` (verifier=`entailment`, markers=`[8]`, comps=`['c1']`): - The Q3 2026 business review shows Tarnwell spend of £17.9m for nine months (17.2% of spend), confirming purchases occurred, but it does not state whether that continuation was permitted. [8] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[5]`, comps=`['c1']`): - The FY2025 annual report notes gaps in consistency of approval evidence for single-source awards and a remediation programme expected to complete by Q3 2026, but it does not state whether the Tarnwell 2026 continuation was permitted. [5] — _reason: _
- `error` (verifier=`entailment`, markers=`[1, 3, 6]`, comps=`['c1']`): - Conclusion (conflicting): the sources support both that a single-source continuation was in place/approved ([1], [3], [6]) and that the relevant exception lapsed on 30 June 2026 with an unresolved control deficiency ([1], [3]); a definitive permission for the whole of 2026 is not stated in the sources. [1] [3] [6] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): **c2 — Approval route and documents that record it** — _reason: _
- `error` (verifier=`entailment`, markers=`[2]`, comps=`['c2']`): - Policy route: competitive tender is required for contracts of £150,000 or more annual value unless an exception is approved under clause 7, and existing contracts remain valid until renewal, extension, or material variation. [2] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[2, 16]`, comps=`['c2']`): - Policy route for single-source: a single-source award requires approval under clause 5.3 where clause 3.4 applies, and single-source awards of £150,000 or more require written CFO approval and Audit Committee ratification at the next scheduled meeting, with reporting to the Audit Committee in the quarter made. [2] [16] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[6]`, comps=`['c1']`): - Recorded Tarnwell route (conflicting detail): the board minutes record an EX-2026-03 request under clause 7 for single-source continuation pending execution of the variation deed. [6] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): - The exception register records EX-2026-03 (clauses 5.3 and 6.4, Tarnwell) as approved by the Board and ratified by the Audit Committee on 7 May 2026, expiring 30 June 2026 (lapsed/on deed). [3] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[11]`, comps=`['c2']`): - The contract register extract records Tarnwell contract KML-TP-2023-01 (annual value £17,940k) with review date 18 June 2026 as compliant. [11] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[12, 13, 14]`, comps=`['c1', 'c2']`): - The variation deed dated 18 June 2026 records the Tarnwell framework agreement variation, and the FY2026 annual report/auditor report describe the revised Tarnwell agreement terms, but these documents do not record the single-source approval route. [12] [13] [14] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[10, 15]`, comps=`['c2']`): - The original 2023 Tarnwell agreement execution is recorded in the signed agreement, while the cited original-agreement fragment does not record the approval route. [10] [15] — _reason: verification timed out after 20s_
- `supported` (verifier=`entailment`, markers=`[9]`, comps=`['c2']`): - The revised agreement section names the Head of Procurement as relationship manager but does not record the single-source approval route. [9] — _reason: Evidence names Head of Procurement and omits approval route._
- `supported` (verifier=`entailment`, markers=`[4]`, comps=`['c2']`): - Control/record evidence: control testing shows C-02 (CFO approval and Audit Committee ratification) was partially effective with one exception. [4] — _reason: Table shows C-02 partially effective with one exception._
- `supported` (verifier=`entailment`, markers=`[7]`, comps=`['c2']`): - Policy requires exception requests and contract records to be held in the contract management system and retained for seven years. [7] — _reason: Evidence requires CMS storage and seven-year retention._
- `supported` (verifier=`entailment`, markers=`[5]`, comps=`['c2']`): - The FY2025 annual report notes gaps in consistency of approval evidence for single-source awards, but it does not identify the complete approval record for Tarnwell. [5] — _reason: Report notes approval-evidence gaps and mentions no Tarnwell record._

### Q12 (multi_document · hard)

- **Status:** `not_answerable` | **Fully Grounded:** `False` | **Abstained:** `True` | **Error:** `False`
- **Latency (ms):** total `10140.48` (server `10119`) | ret `3514.77` | gen `0.0` | ver `0.0`
- **Tokens & Cost:** gen `0/0` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `0/0` (`$0.0` `not_applicable`) | ledger delta `0`

**Submitted Prompt:**
```text
Calculate the service credit, if any, that Tarnwell Polymers owes Kestrelvale for Q3 2026, stating the contractual basis.

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
NOT FOUND IN THIS DOCUMENT
```

### Q13 (multi_document · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `93557.83` (server `93536`) | ret `4852.58` | gen `68573.89` | ver `20008.0`
- **Tokens & Cost:** gen `6373/813` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `4646/0` (`$0.0` `known_free_tier`) | ledger delta `11832`

**Submitted Prompt:**
```text
Does the liability cap in the 2026 variation deed satisfy the group's own procurement policy for critical components? Explain with reference to the relevant clause and figure.

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Yes after 1 July 2026

**[c1] Whether the 2026 variation deed cap satisfies policy (critical components)**
- Post-deed (compliant): The Tarnwell variation deed dated 18 June 2026 raises the liability cap to £750,000 effective 1 July 2026, and internal audit records the revised £750,000 cap as compliant [3]. The Q3 2026 review states the liability cap was raised to £750k [7]. Internal audit finding F-04 (liability cap below policy floor for a critical component supplier) is rated High and partly remediated [5]. PRO-PR-004 version 4.2 was effective 1 January 2026 [9].
- Pre-deed (not compliant / exception): The board minutes record exception EX-2026-03 to retain the existing £250,000 liability cap before the deed takes effect, which is below the £500,000 floor in clause 6.4 for critical components [1]. Internal audit states the original Tarnwell cap was £250,000, no lower-cap approval was recorded, and for 1 January–30 June 2026 the group retained less contractual protection than policy requires, mitigated by £5.0m product liability insurance [3].
- Conflicting figures/positions reported by sources: [1] reports £250,000 (existing cap) versus a £500,000 clause 6.4 floor before the deed takes effect [1]; [3] reports £250,000 raised to £750,000 effective 1 July 2026 (compliant) [3]; [7] reports £750k [7]. The sources support non-compliance before 1 July 2026 and compliance from 1 July 2026, not a single figure for the whole period [1][3][7].

**[c2] Relevant clause and figure (by source)**
- Clause and figure: PRO-PR-004 clause 6.4 requires a liability cap of at least £500,000 for critical components, or a documented approval of a lower cap [3][8]. The operative clause 6.4 states that where a contract relates to a critical component and the supplier’s liability cap is below £500,000, the contract must be approved by the Head of Procurement and Legal before signature, with recorded justification and other protection (insurance, tooling ownership, escrow) [11]. Appendix A designates polymer seals and valve bodies as critical components [8]; internal audit identifies polymer seals and valve bodies as critical components for this supplier [3].
- Exception register: EX-2026-03 records a departure from clauses 5.3 and 6.4 for “Single-source continuation and sub-floor liability / cap, Tarnwell Polymers Ltd,” approved by Board and ratified by Audit Committee, expiring 30 June 2026 (lapsed on deed) [4].
- [2] (original 2023 agreement definitions/interpretation) does not state a liability cap, clause 6.4, or the £500,000 figure [2].
- [6] (2026 variation deed compliance audit rights) does not state the liability cap or clause 6.4 figure [6].
- [10] (original 2023 agreement quality/warranties clause 7) does not state the liability cap; [3] references clause 11.2 of the original agreement, but the text of clause 11.2 is not provided in the sources [3][10].

**Other sources (no relevant liability-cap/policy determination):** FY2025 annual report [12][13], FY2026 annual report [14][15], and KV-440/440X technical specification [16] do not state the 2026 variation deed liability cap or clause 6.4 compliance [12][13][14][15][16].
```

**Citations:**
- `[1]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "4. Procurement exception EX-2026-03. The Head of Procurement presented a request under clause 7 of PRO-PR-004 for an exception covering (a) the continuation of single-source supply from Tarnwell Polymers Ltd pending exec"
- `[2]` `Supplier_Agreement_Original_2023.pdf` p.2–2 (section: `None`, verified: `verified`): "1. Definitions and interpretation 1.1  In this Agreement: \u201cAffiliate\u201d means any entity controlling, controlled by or under common control with a party; \u201cBusiness Day\u201d means a day other than a Saturday, Sunday or public h"
- `[3]` `Internal_Audit_Report_2026.pdf` p.4–4 (section: `None`, verified: `verified`): "Criteria.\nClause 8.2 of PRO-PR-004 requires a purchase order to be raised before the supplier's invoice is received, and prohibits payment where there is no matching purchase order.\nCause.\nTwo of the three orders related"
- `[4]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "The exception register contained four live entries at 30 September 2026.\nThe extract below records the entries relevant to this review.\nEach entry records the clause departed from, the approver and the expiry date.\n| Ref"
- `[5]` `Internal_Audit_Report_2026.pdf` p.2–2 (section: `None`, verified: `verified`): "This review assessed the design and operating effectiveness of controls over procurement and supplier payments for the period 1 January to 30 September 2026.\nThe review covered the Sheffield and Leeds sites and the group"
- `[6]` `Supplier_Agreement_Revised_2026.docx` p.3–3 (section: `8. Compliance audit rights`, verified: `verified`): "## 8. Compliance audit rights\n8.1 A new clause 14.5 shall be inserted as follows:\n\u201c14.5 The Supplier shall permit the Customer, on not less than 30 days' written notice and not more than once in any twelve-month period, "
- `[7]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[8]` `Procurement_and_Compliance_Policy.pdf` p.7–7 (section: `None`, verified: `verified`): "Procurement and Compliance Policy Kestrelvale Manufacturing Ltd \u00b7 08841267\nAppendix A \u2014 Critical components\nThe following categories are designated critical components for the purposes of clause 6.4.\nThe list is maintain"
- `[9]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[10]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "7. Quality, warranties and remedies 7.1  The Supplier warrants that each Product shall conform to the Specification, be free from defects in design, material and workmanship, and comply with all applicable law, including"
- `[11]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "6.1 All contracts must be in writing and must include the group's standard terms on payment, termination, audit, anti-bribery, confidentiality, data protection and governing law, or an approved deviation recorded under c"
- `[12]` `FY2025_Annual_Report.pdf` p.12–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 12 of 20\nStatement of directors' responsibilities\nThe directors are responsible for preparing the Annual Report and the financial statements i"
- `[13]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"
- `[14]` `FY2026_Annual_Report.pdf` p.11–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nDividends\nAn interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (\u00a31,240,000).\nThe directors"
- `[15]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[16]` `Product_Technical_Specifications.pdf` p.1–1 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nTechnical Specification KV-440 / KV-440X \u00b7 Document TS-440 \u00b7 Rev C \u00b7 12 September 2026\nReference KV-440 and KV-440X Valve Series \u2014 Technical Specification\nApplies to KV-440 and KV-440X valve"

**Claim Verification:**
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c1']`): **[c1] Whether the 2026 variation deed cap satisfies policy (critical components)** — _reason: _
- `error` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): - Post-deed (compliant): The Tarnwell variation deed dated 18 June 2026 raises the liability cap to £750,000 effective 1 July 2026, and internal audit records the revised £750,000 cap as compliant [3]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): The Q3 2026 review states the liability cap was raised to £750k [7]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): Internal audit finding F-04 (liability cap below policy floor for a critical component supplier) is rated High and partly remediated [5]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[9]`, comps=`['c1']`): PRO-PR-004 version 4.2 was effective 1 January 2026 [9]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - Pre-deed (not compliant / exception): The board minutes record exception EX-2026-03 to retain the existing £250,000 liability cap before the deed takes effect, which is below the £500,000 floor in clause 6.4 for critical components [1]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): Internal audit states the original Tarnwell cap was £250,000, no lower-cap approval was recorded, and for 1 January–30 June 2026 the group retained less contractual protection than policy requires, mitigated by £5.0m product liability insurance [3]. — _reason: _
- `error` (verifier=`entailment`, markers=`[1, 3, 7]`, comps=`['c1']`): - Conflicting figures/positions reported by sources: [1] reports £250,000 (existing cap) versus a £500,000 clause 6.4 floor before the deed takes effect [1]; [3] reports £250,000 raised to £750,000 effective 1 July 2026 (compliant) [3]; [7] reports £750k [7]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1, 3, 7]`, comps=`['c1']`): The sources support non-compliance before 1 July 2026 and compliance from 1 July 2026, not a single figure for the whole period [1][3][7]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): **[c2] Relevant clause and figure (by source)** — _reason: _
- `error` (verifier=`entailment`, markers=`[3, 8]`, comps=`['c1', 'c2']`): - Clause and figure: PRO-PR-004 clause 6.4 requires a liability cap of at least £500,000 for critical components, or a documented approval of a lower cap [3][8]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): The operative clause 6.4 states that where a contract relates to a critical component and the supplier’s liability cap is below £500,000, the contract must be approved by the Head of Procurement and Legal before signature, with recorded justification and other protection (insurance, tooling ownership, escrow) [11]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[8, 3]`, comps=`['c1']`): Appendix A designates polymer seals and valve bodies as critical components [8]; internal audit identifies polymer seals and valve bodies as critical components for this supplier [3]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): - Exception register: EX-2026-03 records a departure from clauses 5.3 and 6.4 for “Single-source continuation and sub-floor liability / cap, Tarnwell Polymers Ltd,” approved by Board and ratified by Audit Committee, expiring 30 June 2026 (lapsed on deed) [4]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c2']`): - [2] (original 2023 agreement definitions/interpretation) does not state a liability cap, clause 6.4, or the £500,000 figure [2]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[6]`, comps=`['c1', 'c2']`): - [6] (2026 variation deed compliance audit rights) does not state the liability cap or clause 6.4 figure [6]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[10, 3]`, comps=`['c1', 'c2']`): - [10] (original 2023 agreement quality/warranties clause 7) does not state the liability cap; [3] references clause 11.2 of the original agreement, but the text of clause 11.2 is not provided in the sources [3][10]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[12, 13, 14, 15, 16]`, comps=`['c1', 'c2']`): **Other sources (no relevant liability-cap/policy determination):** FY2025 annual report [12][13], FY2026 annual report [14][15], and KV-440/440X technical specification [16] do not state the 2026 variation deed liability cap or clause 6.4 compliance [12][13][14][15][16]. — _reason: _

### Q14 (multi_document · hard)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `118460.21` (server `118444`) | ret `3473.38` | gen `99343.53` | ver `15583.0`
- **Tokens & Cost:** gen `3476/631` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2977/234` (`$0.0` `known_free_tier`) | ledger delta `7318`

**Submitted Prompt:**
```text
The internal audit report says the supplier rebate had not been accrued, while the annual report recognises a rebate. Are these statements contradictory? Explain.

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not contradictory; timing differs

- **[c1] Are these statements contradictory?** No; the two statements are not contradictory [13][16]. The specified sources do not establish a contradiction: [1] shows FY2025 financial statements approved on 12 March 2026 but no rebate accrual [1]; [3] requires a slavery and human trafficking statement where required by section 54 of the Modern Slavery Act 2015, which is unrelated to rebate accrual [3]; [5] sets an original rebate of 0.5% of charges above £12,000,000 payable within 60 days of the contract year end, but does not state accrual treatment [5]; [7] states the FY2026 workbook supports the audited financial statements but is not itself audited [7]; [9] notes the 2026 financial statements were scheduled for approval in March 2027 [9].

- **[c2] Explain.** The internal audit reported that, at 30 September 2026, no rebate had been accrued in management accounts, with an expected rebate of £179,400 under the revised agreement [16]. The same audit records management’s response that a monthly accrual was implemented from the November 2026 close and the full-year rebate of £179,400 was recognised in the draft 2026 financial statements [16]. The FY2026 annual report recognises £179,400 in cost of sales for the year ended 31 December 2026, and the auditor recalculated the entitlement under the revised agreement [13]. The revised agreement provides tiered rebates of 1.0% to 2.0% above £15.0m annual invoiced value and quarterly review of the rebate position [14]. The specified sources for this component do not explain the timing difference: [2] concerns furnace capacity and does not address rebates [2]; [4] contains only a limitations/prohibited-service heading with no rebate detail [4]; [6] requires personal data processing only on documented instructions under UK GDPR, not rebates [6]; [8] shows FY2026 cash flow summary figures but no rebate accrual [8]; [10] contains only a post-balance-sheet-events heading with no detail [10].

- **Other relevant sources/conflicts:** The internal audit also reports prior findings (stock variance reopened, contract register partially closed) unrelated to the rebate [12]. The compliance audit protocol requires a written report within 20 business days of the closing meeting, not rebate accrual [15]. The sources show a compliance difference: the original agreement requires a slavery/human-trafficking statement where required by section 54 of the Modern Slavery Act 2015 [3], while the procurement policy requires suppliers with annual spend above £100,000 to provide a modern slavery statement or written confirmation that they are not required to publish one [11]. The original agreement’s rebate clause and the procurement policy’s sanctions-screening/self-assessment requirements address different obligations; the sources do not reconcile them [5][11].
```

**Citations:**
- `[1]` `FY2025_Annual_Report.pdf` p.17–19 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Retained earnings 42,870 36,390\nTotal equity 46,870 40,390\nThe financial statements were approved by the board on 12 March 2026 and signed on its behalf by Rebecca Thorne, Chief Financial Officer.\nAnnual Report and Accou"
- `[2]` `Board_Meeting_Minutes_2026.docx` p.4–4 (section: `Meeting held 21 October 2026`, verified: `verified`): "3. Capacity. The board considered the case for a third annealing furnace at Sheffield. The Chief Executive explained that the existing furnaces constrained valve-body output at approximately 81% utilisation. The board as"
- `[3]` `Supplier_Agreement_Original_2023.pdf` p.5–5 (section: `None`, verified: `verified`): "14. Anti-bribery, modern slavery and compliance 14.1  The Supplier shall comply with the Bribery Act 2010 and shall not offer or accept any financial or other advantage in connection with this Agreement. 14.2  The Suppli"
- `[4]` `Product_Technical_Specifications.pdf` p.4–4 (section: `None`, verified: `verified`): "11. Limitations and prohibited service"
- `[5]` `Supplier_Agreement_Original_2023.pdf` p.4–4 (section: `None`, verified: `verified`): "8.1  The Supplier shall maintain records of the Charges invoiced in each Contract Year and shall provide a statement of those Charges within 30 days of the end of each Contract Year.\n8.2  Where the aggregate Charges invo"
- `[6]` `Supplier_Agreement_Original_2023.pdf` p.5–5 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "16. Data protection 16.1  Where the Supplier processes personal data on behalf of the Customer it shall do so only on documented instructions and in accordance with the UK GDPR."
- `[7]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Index`, verified: `verified`): "## Sheet: Index\n| Kestrelvale Manufacturing Ltd |  |\n| --- | --- |\n| Consolidated financial statements \u2014 working file |  |\n| Year ended 31 December 2026 |  |\n| Prepared by | Jonathan Peel, Group Financial Controller |\n| "
- `[8]` `Financial_Statements_FY2026.xlsx` p.2–2 (section: `Sheet: Cash Flow`, verified: `verified`): "## Sheet: Cash Flow\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated cash flow statement (summary) |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  | "
- `[9]` `Board_Meeting_Minutes_2026.docx` p.4–4 (section: `Meeting held 3 December 2026`, verified: `verified`): "5. Annual report. The board noted the timetable for approval of the 2026 financial statements in March 2027."
- `[10]` `FY2025_Annual_Report.pdf` p.20–20 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "12. Post balance sheet events"
- `[11]` `Procurement_and_Compliance_Policy.pdf` p.5–5 (section: `None`, verified: `verified`): "11.1 Suppliers with an annual spend above \u00a3100,000 must provide a modern slavery statement or written confirmation that they are not required to publish one.\n11.2 All suppliers must be screened against sanctions lists be"
- `[12]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "| Prior ref | Finding | Reported status | Audit conclusion |\n| --- | --- | --- | --- |\n| IA-2024-07 | Stock count variance above tolerance | Closed 2025 | Reopened \u2014 recurred (F-08) |\n| IA-2025-02 | Contract register inc"
- `[13]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.3–4 (section: `12. Relationship management and transition`, verified: `verified`): "## 12. Relationship management and transition\n12.1 Each party shall appoint a relationship manager with authority to resolve operational issues.\nThe Customer's relationship manager is the Head of Procurement, and the Sup"
- `[15]` `Supplier_Agreement_Revised_2026.docx` p.4–4 (section: `Annex 1 — Compliance audit protocol`, verified: `verified`): "4. Findings shall be recorded in a written report within 20 Business Days of the closing meeting."
- `[16]` `Internal_Audit_Report_2026.pdf` p.3–4 (section: `None`, verified: `verified`): "Owner: Tomasz Wieczorek.\nDue: 30 April 2027.\nF-02 \u2014 FY2026 rebate not accrued (Medium) Condition.\nUnder the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced va"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[13, 16]`, comps=`['c1']`): - **[c1] Are these statements contradictory?** No; the two statements are not contradictory [13][16]. — _reason: Evidence shows different timings, not contradictory._
- `unsupported` (verifier=`lexical`, markers=`[1, 3, 5, 7, 9]`, comps=`['c1']`): The specified sources do not establish a contradiction: [1] shows FY2025 financial statements approved on 12 March 2026 but no rebate accrual [1]; [3] requires a slavery and human trafficking statement where required by section 54 of the Modern Slavery Act 2015, which is unrelated to rebate accrual [3]; [5] sets an original rebate of 0.5% of charges above £12,000,000 payable within 60 days of the contract year end, but does not state accrual treatment [5]; [7] states the FY2026 workbook supports the audited financial statements but is not itself audited [7]; [9] notes the 2026 financial statements were scheduled for approval in March 2027 [9]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[16]`, comps=`['c2']`): - **[c2] Explain.** The internal audit reported that, at 30 September 2026, no rebate had been accrued in management accounts, with an expected rebate of £179,400 under the revised agreement [16]. — _reason: Audit states no accrual at 30 Sept and £179,400 expected._
- `supported` (verifier=`entailment`, markers=`[16]`, comps=`['c1']`): The same audit records management’s response that a monthly accrual was implemented from the November 2026 close and the full-year rebate of £179,400 was recognised in the draft 2026 financial statements [16]. — _reason: Management response matches accrual timing and amount._
- `supported` (verifier=`entailment`, markers=`[13]`, comps=`['c1']`): The FY2026 annual report recognises £179,400 in cost of sales for the year ended 31 December 2026, and the auditor recalculated the entitlement under the revised agreement [13]. — _reason: Report shows £179,400 recognised and auditor recalculated entitlement._
- `unsupported` (verifier=`lexical`, markers=`[14]`, comps=`['c1']`): The revised agreement provides tiered rebates of 1.0% to 2.0% above £15.0m annual invoiced value and quarterly review of the rebate position [14]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[2, 4, 6, 8, 10]`, comps=`['c2']`): The specified sources for this component do not explain the timing difference: [2] concerns furnace capacity and does not address rebates [2]; [4] contains only a limitations/prohibited-service heading with no rebate detail [4]; [6] requires personal data processing only on documented instructions under UK GDPR, not rebates [6]; [8] shows FY2026 cash flow summary figures but no rebate accrual [8]; [10] contains only a post-balance-sheet-events heading with no detail [10]. — _reason: Each cited source lacks rebate timing explanation as claimed._
- `supported` (verifier=`entailment`, markers=`[12]`, comps=`['c2']`): - **Other relevant sources/conflicts:** The internal audit also reports prior findings (stock variance reopened, contract register partially closed) unrelated to the rebate [12]. — _reason: Prior findings listed are unrelated to rebate._
- `supported` (verifier=`entailment`, markers=`[15]`, comps=`['c2']`): The compliance audit protocol requires a written report within 20 business days of the closing meeting, not rebate accrual [15]. — _reason: Protocol requires report within 20 business days, no rebate._
- `unsupported` (verifier=`lexical`, markers=`[3, 11]`, comps=`['c1']`): The sources show a compliance difference: the original agreement requires a slavery/human-trafficking statement where required by section 54 of the Modern Slavery Act 2015 [3], while the procurement policy requires suppliers with annual spend above £100,000 to provide a modern slavery statement or written confirmation that they are not required to publish one [11]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[5, 11]`, comps=`['c1']`): The original agreement’s rebate clause and the procurement policy’s sanctions-screening/self-assessment requirements address different obligations; the sources do not reconcile them [5][11]. — _reason: Sources show different obligations and no reconciliation._

### Q15 (multi_document · medium)

- **Status:** `error` | **Fully Grounded:** `None` | **Abstained:** `False` | **Error:** `True`
- **Latency (ms):** total `171502.94` (server `unknown`) | ret `5364.42` | gen `166094.23` | ver `unknown`
- **Tokens & Cost:** gen `unknown/unknown` (unknown, `$unknown` `unknown`) | ver `unknown/unknown` (`$unknown` `unknown`) | ledger delta `0`

**Submitted Prompt:**
```text
Does the supplier spend workbook reconcile to the income statement, and which supplier accounted for the largest share of FY2026 spend?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
[EMPTY RESPONSE]
```

**Errors:** `{"has_error": true, "timed_out": false, "request_error": null, "sse_errors": [{"code": "generation_timeout", "message": "The model did not start answering within 30s after one retry. Try again or switch model in SETTINGS."}], "done_payload": {"ok": false, "error": "generation_timeout"}, "invalid_markers_removed": 0}`

### Q16 (contradiction_version · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `84158.25` (server `84142`) | ret `4255.32` | gen `61265.11` | ver `18521.0`
- **Tokens & Cost:** gen `5213/692` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2957/221` (`$0.0` `known_free_tier`) | ledger delta `9083`

**Submitted Prompt:**
```text
Two documents give different figures for the Tarnwell price reduction. Which figure applies, from what date, and which document governs?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 4.0% from Price Reduction Date

**[c1] Which figure applies, from what date?**
- The Supplier Agreement Revised 2026 Deed (Tarnwell) states: “With effect from the Price Reduction Date, the Charges set out in Schedule 2 to the Original Agreement shall be reduced by 4.0 per cent.” [1]
- The same Deed states the reduction applies to all Products in Schedule 1 (and any Product added later unless agreed otherwise in writing), is not retrospective, and is applied to Charges in force immediately before the Price Reduction Date (not any earlier list price) [1].
- The actual calendar value of the “Price Reduction Date” is not stated in the provided sources; the excerpt only uses that defined term [1].
- The Original 2023 Tarnwell Framework Supply Agreement gives a different pricing mechanism (not a reduction): Charges may be adjusted once per Contract Year by written agreement by no more than the RPI change over the preceding twelve months, subject to a cap of 4 per cent in any Contract Year, effective 1 March [14].
- The FY2026 Annual Report reports a later price review outcome (no change to schedule prices because CPI movement was below the 1.0% threshold), which is a review result, not a stated price-reduction figure in the contract [12].
- The other sources listed for this component do not state a Tarnwell price-reduction figure or date: [3] covers policy review/effective-date rules, [5] covers product specification revisions, [6] covers tendering rules, and [8] covers the liability-cap amendment [3][5][6][8].

**[c2] Which document governs?**
- For the price-reduction subject matter, the Supplier Agreement Revised 2026 Deed governs: it states it is the entire agreement between the parties in respect of its subject matter and supersedes all prior negotiations, representations and understandings relating to it [7].
- The 2026 Deed amends the Original Agreement by reducing Charges in Schedule 2 and by replacing clause 11.2 (liability cap) [1][8].
- The Original 2023 Framework Supply Agreement (KML-TP-2023-01, Kestrelvale Manufacturing Ltd and Tarnwell Polymers Ltd, dated 1 March 2023, term to 28 February 2028) remains the framework agreement being amended [9][10].
- Both the Original Agreement and the 2026 Deed state they are governed by the laws of England and Wales and submit to the exclusive jurisdiction of the courts of England and Wales [2][7].
- The Procurement and Compliance Policy is an internal policy (not a Tarnwell contract); it sets contracting/procurement controls and states policy changes apply only to commitments made after the effective date (subject to clause 4.6) [4][3].
- Other provided documents do not govern the Tarnwell price reduction: [5] is product technical specifications, [11] reports customer concentration, [13] is the FY2025 annual report cover/contents, [15] records exception-register entries (including Tarnwell EX-2026-03), and [16] is the internal audit summary [5][11][13][15][16].
```

**Citations:**
- `[1]` `Supplier_Agreement_Revised_2026.docx` p.1–2 (section: `3. Reduction in Charges`, verified: `verified`): "## 3. Reduction in Charges\n3.1 With effect from the Price Reduction Date, the Charges set out in Schedule 2 to the Original Agreement shall be reduced by 4.0 per cent.\nThe reduced Charges are set out in Annex 2 to this D"
- `[2]` `Supplier_Agreement_Original_2023.pdf` p.5–5 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "19. Governing law and disputes 19.1  This Agreement and any dispute arising out of or in connection with it are governed by the laws of England and Wales. 19.2  The parties submit to the exclusive jurisdiction of the cou"
- `[3]` `Procurement_and_Compliance_Policy.pdf` p.6–6 (section: `None`, verified: `verified`): "15. Review 15.1 This policy is reviewed at least every 24 months, or earlier if there is a material change in law, organisational structure or risk appetite. 15.2 Proposed changes must be consulted on with the Audit Comm"
- `[4]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "6.1 All contracts must be in writing and must include the group's standard terms on payment, termination, audit, anti-bribery, confidentiality, data protection and governing law, or an approved deviation recorded under c"
- `[5]` `Product_Technical_Specifications.pdf` p.7–7 (section: `None`, verified: `verified`): "Revision Date Change ECN\nA 14 May 2019 Initial release, KV-440 only ECN-0441\nB 4 March 2024 Added 50 mm flanged model; revised seat material ECN-0912\nC 12 September 2026 Added KV-440X; revised derating table; new section"
- `[6]` `Procurement_and_Compliance_Policy.pdf` p.2–3 (section: `None`, verified: `partial`): "Page 2 of 8\n4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.\n4."
- `[7]` `Supplier_Agreement_Revised_2026.docx` p.4–4 (section: `13. General`, verified: `verified`): "## 13. General\n13.1 This Deed is the entire agreement between the parties in respect of its subject matter and supersedes all prior negotiations, representations and understandings relating to it.\n13.2 No variation of th"
- `[8]` `Supplier_Agreement_Revised_2026.docx` p.2–2 (section: `5. Liability`, verified: `verified`): "## 5. Liability\n5.1 Clause 11.2 of the Original Agreement shall be deleted and replaced with the following:\n\u201c11.2 Subject to clause 11.1, the Supplier's total aggregate liability arising under or in connection with this "
- `[9]` `Supplier_Agreement_Original_2023.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nFramework Supply Agreement Dated 1 March 2023\n| Reference | Framework Supply Agreement \u2014 Tarnwell Polymers Ltd |\n| --- | --- |\n| Supplier | Tarnwell Polymers Ltd |\n| Supplier number | SUP-00"
- `[10]` `FY2025_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Polymer seals and valve bodies are sourced principally from Tarnwell Polymers Ltd, which accounted for 19.1% of cost of sales in 2025.\nA sustained interruption at Tarnwell, or an adverse commercial dispute, would affect "
- `[11]` `FY2026_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "No single customer represented more than 9% of revenue.\nThe ten largest customers accounted for 33%.\nRevenue remains sensitive to the timing of regulated capital programmes."
- `[12]` `FY2026_Annual_Report.pdf` p.11–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nDividends\nAn interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (\u00a31,240,000).\nThe directors"
- `[13]` `FY2025_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 12 March 2026\nThis document contains forward-looking statements.\nActual outcomes may differ material"
- `[14]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "5. Charges, invoicing and payment 5.1  The Charges for each Product are set out in Schedule 2 and are exclusive of value added tax, which shall be added where applicable. 5.2  The Supplier shall invoice the Customer mont"
- `[15]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "The exception register contained four live entries at 30 September 2026.\nThe extract below records the entries relevant to this review.\nEach entry records the clause departed from, the approver and the expiry date.\n| Ref"
- `[16]` `Internal_Audit_Report_2026.pdf` p.2–2 (section: `None`, verified: `verified`): "This review assessed the design and operating effectiveness of controls over procurement and supplier payments for the period 1 January to 30 September 2026.\nThe review covered the Sheffield and Leeds sites and the group"

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): - The Supplier Agreement Revised 2026 Deed (Tarnwell) states: “With effect from the Price Reduction Date, the Charges set out in Schedule 2 to the Original Agreement shall be reduced by 4.0 per cent.” [1] — _reason: _
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - The same Deed states the reduction applies to all Products in Schedule 1 (and any Product added later unless agreed otherwise in writing), is not retrospective, and is applied to Charges in force immediately before the Price Reduction Date (not any earlier list price) [1]. — _reason: Evidence states all listed assertions in clauses 3.2-3.4._
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - The actual calendar value of the “Price Reduction Date” is not stated in the provided sources; the excerpt only uses that defined term [1]. — _reason: Evidence uses defined term but gives no calendar date._
- `unsupported` (verifier=`lexical`, markers=`[14]`, comps=`['c1']`): - The Original 2023 Tarnwell Framework Supply Agreement gives a different pricing mechanism (not a reduction): Charges may be adjusted once per Contract Year by written agreement by no more than the RPI change over the preceding twelve months, subject to a cap of 4 per cent in any Contract Year, effective 1 March [14]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[12]`, comps=`['c1']`): - The FY2026 Annual Report reports a later price review outcome (no change to schedule prices because CPI movement was below the 1.0% threshold), which is a review result, not a stated price-reduction figure in the contract [12]. — _reason: Evidence reports no-change price review outcome, not a reduction figure._
- `supported` (verifier=`entailment`, markers=`[3, 5, 6, 8]`, comps=`['c1']`): - The other sources listed for this component do not state a Tarnwell price-reduction figure or date: [3] covers policy review/effective-date rules, [5] covers product specification revisions, [6] covers tendering rules, and [8] covers the liability-cap amendment [3][5][6][8]. — _reason: Cited passages match described topics and contain no Tarnwell price reduction._
- `unsupported` (verifier=`lexical`, markers=`[7]`, comps=`['c2']`): - For the price-reduction subject matter, the Supplier Agreement Revised 2026 Deed governs: it states it is the entire agreement between the parties in respect of its subject matter and supersedes all prior negotiations, representations and understandings relating to it [7]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1, 8]`, comps=`['c1']`): - The 2026 Deed amends the Original Agreement by reducing Charges in Schedule 2 and by replacing clause 11.2 (liability cap) [1][8]. — _reason: _
- `partial` (verifier=`entailment`, markers=`[9, 10]`, comps=`['c1']`): - The Original 2023 Framework Supply Agreement (KML-TP-2023-01, Kestrelvale Manufacturing Ltd and Tarnwell Polymers Ltd, dated 1 March 2023, term to 28 February 2028) remains the framework agreement being amended [9][10]. — _reason: Parties, date, term supported; agreement number and "being amended" missing._
- `unsupported` (verifier=`lexical`, markers=`[2, 7]`, comps=`['c2']`): - Both the Original Agreement and the 2026 Deed state they are governed by the laws of England and Wales and submit to the exclusive jurisdiction of the courts of England and Wales [2][7]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[4, 3]`, comps=`['c2', 'c1']`): - The Procurement and Compliance Policy is an internal policy (not a Tarnwell contract); it sets contracting/procurement controls and states policy changes apply only to commitments made after the effective date (subject to clause 4.6) [4][3]. — _reason: Policy controls and effective-date rule stated; document is internal policy._
- `supported` (verifier=`entailment`, markers=`[5, 11, 13, 15, 16]`, comps=`['c2']`): - Other provided documents do not govern the Tarnwell price reduction: [5] is product technical specifications, [11] reports customer concentration, [13] is the FY2025 annual report cover/contents, [15] records exception-register entries (including Tarnwell EX-2026-03), and [16] is the internal audit summary [5][11][13][15][16]. — _reason: Each cited source matches description and does not govern price reduction._

### Q17 (contradiction_version · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `88493.99` (server `88480`) | ret `2767.41` | gen `65647.99` | ver `20007.0`
- **Tokens & Cost:** gen `9767/507` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `4259/0` (`$0.0` `known_free_tier`) | ledger delta `14533`

**Submitted Prompt:**
```text
How much notice must Kestrelvale give to terminate the Tarnwell agreement for convenience, and has this changed during 2026?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: 180 days, changed in 2026

- **Current notice required:** The 2026 variation changed termination for convenience from 90 days to 180 days, with an early termination fee. [6] [10] The board approved this term on 18 June 2026. [10] [18] The variation deed is dated 18 June 2026 and states an Effective Date of 1 July 2026, from which the original agreement is varied (it also states a separate Price Reduction Date of 1 August 2026). [3] [14] The Q3 2026 business review states the variation deed was executed 18 June 2026, effective 1 July 2026. [11] [24] The internal audit report notes the variation deed dated 18 June 2026 takes effect from 1 July 2026. [8] [16]
- **Original term (before the change):** The original 1 March 2023 Tarnwell agreement allowed either party to terminate for convenience by giving not less than 90 days' written notice, with no termination fee payable. [2]
- **Supporting context in other relevant documents:** The FY2026 annual report describes the revised Tarnwell agreement as a significant commercial change and assumes the Tarnwell agreement operates as signed. [1] [21] [26] The FY2025 annual report reported negotiations to extend the Tarnwell agreement were at an advanced stage. [5] The FY2026 supplier spend analysis shows Tarnwell's last contract review as 18 June 2026 and payment terms of 45 days. [12] The auditor's report refers to the revised agreement with Tarnwell Polymers Ltd. [25]

**Conflict note (not about notice):** Sources conflict on related variation terms: the FY2026 annual report states a 4.0% price reduction from 1 August 2026, while board minutes state a 4.5% reduction effective 1 July 2026 and the Q3 review states a 4.5% reduction effective 1 July 2026; the variation deed distinguishes an Effective Date (1 July 2026) from a Price Reduction Date (1 August 2026). [1] [10] [11] [14] The notice-period change itself is consistently reported as 90 days to 180 days. [2] [6] [10]
```

**Citations:**
- `[1]` `FY2026_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.\nThis is the fourth consecutive year of dividend growth.\nThe board has also approved a \u00a34.2m investment in a th"
- `[2]` `Supplier_Agreement_Original_2023.pdf` p.4–4 (section: `None`, verified: `verified`): "12. Termination 12.1  Either party may terminate this Agreement immediately by written notice if the other commits a material breach that is not remedied within 30 days of notice, or becomes insolvent. 12.2  The Customer"
- `[3]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[5]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"
- `[6]` `FY2026_Annual_Report.pdf` p.4–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.\nDaniel Okafor\nChief E"
- `[8]` `Internal_Audit_Report_2026.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nInternal Audit Report Procurement and supplier payments \u00b7 Period 1 January to 30 September 2026\n| Reference | Internal Audit Report \u2014 Procurement and Supplier Payments |\n| --- | --- |\n| Repo"
- `[10]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "extension of the term from 28 February 2028 to 28 February 2031;\na price reduction of 4.5% effective from 1 July 2026;\nreplacement of the flat 0.5% rebate with tiered rebates of 1.0% to 2.0% above \u00a315.0m;\nan increase in "
- `[11]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[12]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `1. Definitions and interpretation`, verified: `verified`): "## 1. Definitions and interpretation\n1.1 In this Deed, unless the context otherwise requires, words and expressions defined in the Original Agreement have the same meanings when used in this Deed.\n1.2 \u201cEffective Date\u201d me"
- `[16]` `Internal_Audit_Report_2026.pdf` p.4–4 (section: `None`, verified: `verified`): "Criteria.\nClause 8.2 of PRO-PR-004 requires a purchase order to be raised before the supplier's invoice is received, and prohibits payment where there is no matching purchase order.\nCause.\nTwo of the three orders related"
- `[18]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "1. Variation of the Tarnwell Polymers agreement. The Chief Financial Officer presented the negotiated terms of a variation deed with Tarnwell Polymers Ltd. The principal terms were:"
- `[21]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[24]` `Q3_2026_Business_Review.pptx` p.2–2 (section: `Slide 2`, verified: `verified`): "## Slide 2\nAgenda\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Trading performance \u2014 nine months to September\n\u2022 Segment review\n\u2022 Procurement and the Tarnwell variation\n\u2022 Operational metrics: delivery, qualit"
- `[25]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[26]` `FY2026_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Tarnwell Polymers Ltd supplied 17.4% of the group's cost of sales in 2026.\nThe revised agreement to 2031 reduces contractual uncertainty but does not remove operational dependence.\nDual-tooling now covers 61% of critical"

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[6, 10]`, comps=`['c1']`): - **Current notice required:** The 2026 variation changed termination for convenience from 90 days to 180 days, with an early termination fee. [6] [10] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[10, 18]`, comps=`['c1']`): The board approved this term on 18 June 2026. [10] [18] — _reason: _
- `error` (verifier=`entailment`, markers=`[3, 14]`, comps=`['c1']`): The variation deed is dated 18 June 2026 and states an Effective Date of 1 July 2026, from which the original agreement is varied (it also states a separate Price Reduction Date of 1 August 2026). [3] [14] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[11, 24]`, comps=`['c1']`): The Q3 2026 business review states the variation deed was executed 18 June 2026, effective 1 July 2026. [11] [24] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[8, 16]`, comps=`['c1']`): The internal audit report notes the variation deed dated 18 June 2026 takes effect from 1 July 2026. [8] [16] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c1']`): - **Original term (before the change):** The original 1 March 2023 Tarnwell agreement allowed either party to terminate for convenience by giving not less than 90 days' written notice, with no termination fee payable. [2] — _reason: _
- `error` (verifier=`entailment`, markers=`[1, 21, 26]`, comps=`['c1']`): - **Supporting context in other relevant documents:** The FY2026 annual report describes the revised Tarnwell agreement as a significant commercial change and assumes the Tarnwell agreement operates as signed. [1] [21] [26] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): The FY2025 annual report reported negotiations to extend the Tarnwell agreement were at an advanced stage. [5] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[12]`, comps=`['c1']`): The FY2026 supplier spend analysis shows Tarnwell's last contract review as 18 June 2026 and payment terms of 45 days. [12] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[25]`, comps=`['c1']`): The auditor's report refers to the revised agreement with Tarnwell Polymers Ltd. [25] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1, 10, 11, 14]`, comps=`['c1']`): **Conflict note (not about notice):** Sources conflict on related variation terms: the FY2026 annual report states a 4.0% price reduction from 1 August 2026, while board minutes state a 4.5% reduction effective 1 July 2026 and the Q3 review states a 4.5% reduction effective 1 July 2026; the variation deed distinguishes an Effective Date (1 July 2026) from a Price Reduction Date (1 August 2026). [1] [10] [11] [14] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[2, 6, 10]`, comps=`['c1']`): The notice-period change itself is consistently reported as 90 days to 180 days. [2] [6] [10] — _reason: verification timed out after 20s_

### Q18 (contradiction_version · hard)

- **Status:** `not_answerable` | **Fully Grounded:** `False` | **Abstained:** `True` | **Error:** `False`
- **Latency (ms):** total `11275.74` (server `11252`) | ret `3473.2` | gen `0.0` | ver `0.0`
- **Tokens & Cost:** gen `0/0` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `0/0` (`$0.0` `not_applicable`) | ledger delta `0`

**Submitted Prompt:**
```text
Reconcile the procurement saving claimed in the Q3 business review with the executed variation deed. Quantify any difference.

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
NOT FOUND IN THIS DOCUMENT
```

### Q19 (contradiction_version · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `119444.96` (server `119405`) | ret `4800.31` | gen `74450.57` | ver `40019.0`
- **Tokens & Cost:** gen `4976/936` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `7424/0` (`$0.0` `known_free_tier`) | ledger delta `13336`

**Submitted Prompt:**
```text
A new supplier contract was signed on 12 March 2026 with an estimated annual value of £200,000. Which competitive-tender threshold applied, and does the answer change for the 2023 Tarnwell agreement?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: £150,000 tender threshold

**[c1] Which competitive-tender threshold applied (new contract, 12 March 2026, £200,000)?**
- PRO-PR-004 v4.2 (effective 1 January 2026) requires that contracts with an estimated annual value of £150,000 or more be awarded following a competitive tender involving at least three suppliers, unless an exception is approved [7][15]. [15] records that v4.2 reduced the tender threshold and superseded v3.1 (effective 1 March 2023) [15].
- The Board Minutes confirm v4.2 was in force since 1 January 2026 and that the tender threshold was £150,000 [5].
- [1] contains the “Competitive tendering” heading only and does not state the threshold amount [1]. [3] reports KPIs and does not state a tender threshold [3]. [9] provides glossary definitions but no tender threshold amount [9]. [11] defines “Estimated annual value” and “Single source” but does not state the threshold figure [11].
- Conclusion: For a new contract signed on 12 March 2026 with an estimated annual value of £200,000 (above £150,000), the £150,000 competitive-tender threshold applied [5][7][11][15].

**Conflicting figures reported in sources (different provisions, not the same threshold):** The FY2026 Annual Report states the revised Tarnwell agreement uses rebate tiers above £15.0m annual spend and raises the liability cap from £250,000 to £750,000 [4]. The Board Minutes, Internal Audit Report, and Procurement Policy state the competitive-tender threshold as £150,000 [5][6][7]. The sources do not state that £15.0m or £250,000 is the competitive-tender threshold [4][5][6][7].

**[c2] Does the answer change for the 2023 Tarnwell agreement?**
- Original 2023 agreement: It commenced on 1 March 2023 and continued until 28 February 2028 unless terminated earlier [10]; its schedules (change control/approved subcontractors) do not state a tender threshold [2]. [13] states the agreement ran to 28 February 2028 and extension negotiations were advanced [13]. [14] contains confidentiality terms only [14].
- Policy/treatment: Internal Audit states the 2023 Tarnwell agreement (estimated five-year value £91.2m) was awarded as a single-source continuation and not competitively tendered since 2019, and it cites PRO-PR-004 clause 4.1 (£150,000 threshold) and clause 4.6 (contracts awarded before the effective date remain valid until next renewal, extension, or material variation) [6][7]. [12] records audit work on tendering/awards and rebate reconciliation following the variation deed [12].
- 2026 variation: A variation deed dated 18 June 2026 relates to the 1 March 2023 agreement [8]; it reduced Charges by 4.0% from the Price Reduction Date (not retrospective) [16]. The FY2026 Annual Report states the revised agreement extends the term to 28 February 2031 and changes price mechanism/rebate tiers/liability cap [4]. Clause 4.6 treats changes to term, price mechanism, liability provisions, or scope as material variations requiring compliance at that point [7].
- Answer/limitation: The answer changes by timing. The £150,000 v4.2 threshold was in force from 1 January 2026 [5][15], but the 2023 agreement was awarded before that effective date and was grandfathered under clause 4.6 until a renewal, extension, or material variation [6][7][15]. The sources do not state the tender-threshold figure in the v3.1 policy in force on 1 March 2023, so the exact threshold applicable at the original 2023 award is not stated in the sources [15]. The 2026 variation/extension triggered the v4.2 compliance point [4][6][7][8][16], and the Board noted compliance would be assessed at the next variation [5], but the sources do not state whether a competitive tender was completed for the 2023 Tarnwell agreement or its 2026 variation [5][6].
```

**Citations:**
- `[1]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "4. Competitive tendering"
- `[2]` `Supplier_Agreement_Original_2023.pdf` p.7–8 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Schedule 6 \u2014 Change control\n1  No change to a Specification, a Product, a manufacturing process or a subcontractor may be implemented without a written change request accepted by the Customer.\n2  A change request shall s"
- `[3]` `FY2025_Annual_Report.pdf` p.7–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Segment profit is stated before central costs, which comprise group functions, board costs and share-based payments.\nSegment assets and liabilities are not reported to the chief operating decision maker and are therefore"
- `[4]` `FY2026_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.\nThis is the fourth consecutive year of dividend growth.\nThe board has also approved a \u00a34.2m investment in a th"
- `[5]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "3. Procurement policy. The Head of Procurement confirmed that the revised policy (version 4.2) had been in force since 1 January 2026 and that the tender threshold was now \u00a3150,000. The board noted that the 2023 agreemen"
- `[6]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[7]` `Procurement_and_Compliance_Policy.pdf` p.2–3 (section: `None`, verified: `partial`): "Page 2 of 8\n4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.\n4."
- `[8]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[9]` `Internal_Audit_Report_2026.pdf` p.8–9 (section: `None`, verified: `verified`): "| Term | Meaning |\n| --- | --- |\n| CFO | Chief Financial Officer |\n| Critical component | A component designated in Appendix A of PRO-PR-004 |\n| DAP / DDP | Incoterms 2020 delivery terms (delivered at place / delivered d"
- `[10]` `Supplier_Agreement_Original_2023.pdf` p.2–2 (section: `None`, verified: `verified`): "3. Term 3.1  This Agreement commences on 1 March 2023 and, unless terminated earlier in accordance with clause 12, continues until 28 February 2028. 3.2  The parties shall meet not later than six months before the expiry"
- `[11]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "3.1 \u201cContract\u201d means any agreement, purchase order or standing arrangement under which the group becomes liable to pay a supplier, including renewals and extensions.\n3.2 \u201cCritical component\u201d means a component listed in A"
- `[12]` `Internal_Audit_Report_2026.pdf` p.9–10 (section: `None`, verified: `partial`): "Page 9 of 10\nInternal Audit Report \u2014 Procurement and Supplier Payments Kestrelvale Manufacturing Ltd \u00b7 08841267\n| Workstream | Procedures performed | Days | Output |\n| --- | --- | --- | --- |\n| Planning and risk assessme"
- `[13]` `FY2025_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Polymer seals and valve bodies are sourced principally from Tarnwell Polymers Ltd, which accounted for 19.1% of cost of sales in 2025.\nA sustained interruption at Tarnwell, or an adverse commercial dispute, would affect "
- `[14]` `Supplier_Agreement_Original_2023.pdf` p.5–5 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "15. Confidentiality 15.1  Each party shall keep confidential all information disclosed by the other that is marked confidential or would reasonably be understood to be confidential, and shall use it only for the purposes"
- `[15]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[16]` `Supplier_Agreement_Revised_2026.docx` p.1–2 (section: `3. Reduction in Charges`, verified: `verified`): "## 3. Reduction in Charges\n3.1 With effect from the Price Reduction Date, the Charges set out in Schedule 2 to the Original Agreement shall be reduced by 4.0 per cent.\nThe reduced Charges are set out in Annex 2 to this D"

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[7, 15]`, comps=`['c1']`): - PRO-PR-004 v4.2 (effective 1 January 2026) requires that contracts with an estimated annual value of £150,000 or more be awarded following a competitive tender involving at least three suppliers, unless an exception is approved [7][15]. [15] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[15]`, comps=`['c2', 'c1']`): records that v4.2 reduced the tender threshold and superseded v3.1 (effective 1 March 2023) [15]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): - The Board Minutes confirm v4.2 was in force since 1 January 2026 and that the tender threshold was £150,000 [5]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1, 3]`, comps=`['c1']`): - [1] contains the “Competitive tendering” heading only and does not state the threshold amount [1]. [3] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3, 9]`, comps=`['c1']`): reports KPIs and does not state a tender threshold [3]. [9] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[9, 11]`, comps=`['c1']`): provides glossary definitions but no tender threshold amount [9]. [11] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): defines “Estimated annual value” and “Single source” but does not state the threshold figure [11]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[5, 7, 11, 15]`, comps=`['c1']`): - Conclusion: For a new contract signed on 12 March 2026 with an estimated annual value of £200,000 (above £150,000), the £150,000 competitive-tender threshold applied [5][7][11][15]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[4]`, comps=`['c2', 'c1']`): **Conflicting figures reported in sources (different provisions, not the same threshold):** The FY2026 Annual Report states the revised Tarnwell agreement uses rebate tiers above £15.0m annual spend and raises the liability cap from £250,000 to £750,000 [4]. — _reason: _
- `error` (verifier=`entailment`, markers=`[5, 6, 7]`, comps=`['c1']`): The Board Minutes, Internal Audit Report, and Procurement Policy state the competitive-tender threshold as £150,000 [5][6][7]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[4, 5, 6, 7]`, comps=`['c1']`): The sources do not state that £15.0m or £250,000 is the competitive-tender threshold [4][5][6][7]. — _reason: _
- `error` (verifier=`entailment`, markers=`[10, 2, 13]`, comps=`['c2']`): - Original 2023 agreement: It commenced on 1 March 2023 and continued until 28 February 2028 unless terminated earlier [10]; its schedules (change control/approved subcontractors) do not state a tender threshold [2]. [13] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[13, 14]`, comps=`['c2']`): states the agreement ran to 28 February 2028 and extension negotiations were advanced [13]. [14] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[14]`, comps=`['c1']`): contains confidentiality terms only [14]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[6, 7, 12]`, comps=`['c2']`): - Policy/treatment: Internal Audit states the 2023 Tarnwell agreement (estimated five-year value £91.2m) was awarded as a single-source continuation and not competitively tendered since 2019, and it cites PRO-PR-004 clause 4.1 (£150,000 threshold) and clause 4.6 (contracts awarded before the effective date remain valid until next renewal, extension, or material variation) [6][7]. [12] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[12]`, comps=`['c2']`): records audit work on tendering/awards and rebate reconciliation following the variation deed [12]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[8, 16]`, comps=`['c2']`): - 2026 variation: A variation deed dated 18 June 2026 relates to the 1 March 2023 agreement [8]; it reduced Charges by 4.0% from the Price Reduction Date (not retrospective) [16]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[4]`, comps=`['c2']`): The FY2026 Annual Report states the revised agreement extends the term to 28 February 2031 and changes price mechanism/rebate tiers/liability cap [4]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): Clause 4.6 treats changes to term, price mechanism, liability provisions, or scope as material variations requiring compliance at that point [7]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`none`, markers=`[]`, comps=`['c2']`): - Answer/limitation: The answer changes by timing. — _reason: _
- `error` (verifier=`entailment`, markers=`[5, 15, 6, 7]`, comps=`['c2', 'c1']`): The £150,000 v4.2 threshold was in force from 1 January 2026 [5][15], but the 2023 agreement was awarded before that effective date and was grandfathered under clause 4.6 until a renewal, extension, or material variation [6][7][15]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[15]`, comps=`['c2', 'c1']`): The sources do not state the tender-threshold figure in the v3.1 policy in force on 1 March 2023, so the exact threshold applicable at the original 2023 award is not stated in the sources [15]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[4, 6, 7, 8, 16, 5]`, comps=`['c1', 'c2']`): The 2026 variation/extension triggered the v4.2 compliance point [4][6][7][8][16], and the Board noted compliance would be assessed at the next variation [5], but the sources do not state whether a competitive tender was completed for the 2023 Tarnwell agreement or its 2026 variation [5][6]. — _reason: verification timed out after 20s_

### Q20 (contradiction_version · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `72604.29` (server `72588`) | ret `2279.39` | gen `50262.06` | ver `20007.0`
- **Tokens & Cost:** gen `9187/578` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `3288/0` (`$0.0` `known_free_tier`) | ledger delta `13053`

**Submitted Prompt:**
```text
A product liability incident involving Tarnwell components occurred on 15 June 2026. Which liability cap applies to that incident?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: £250,000 cap applies

**Applicable cap (15 June 2026 incident):** The original Tarnwell agreement set the Supplier's total aggregate liability cap at £250,000 (subject to clause 11.1) [8]. The 2026 variation deed replaced this with a £750,000 cap, but states, “The increase in the cap applies to acts and omissions occurring on or after the Effective Date” [1]. The Q3 2026 Business Review reports the variation deed was executed 18 June 2026 and effective 1 July 2026, with the liability cap raised to £750k [2]; the internal audit report confirms the deed dated 18 June 2026 raises the cap to £750,000 with effect from 1 July 2026 [23]. Because 15 June 2026 is before the 1 July 2026 effective date, the sources support the £250,000 cap for that incident [1][2][6][8][23].

**Supporting/conflicting source positions (reported):**
- £250,000 (original/pre-effective contractual cap): original agreement clause 11.2 (£250,000) [8]; February 2026 board minutes record retaining the existing £250,000 cap before the deed takes effect [6]; internal audit states the original cap was £250,000 and that for 1 January to 30 June 2026 the group retained less contractual protection than policy requires [23].
- £750,000 (revised cap, effective on/after Effective Date/1 July 2026): revised deed clause 11.2 (£750,000) [1]; Q3 review and board minutes (18 June 2026) report the increase to £750,000 [2][18]; CEO review and Chair statement report the cap raised/increased to £750,000 [13][22]; FY2026 annual report notes the revised cap is £750,000 [3]; internal audit confirms £750,000 effective 1 July 2026 [23].
- £500,000 (policy floor, not the incident contract cap): procurement policy requires a liability cap of at least £500,000 for critical-component contracts or documented approval for a lower cap [9][24]; the internal audit found the £250,000 Tarnwell cap was below this floor for the pre-1 July 2026 period [23].

**Sufficiency note:** The sources do not provide the deed's defined "Effective Date" text beyond the deed's own term and the 1 July 2026 effective date reported in [2][23], but those sources consistently place the increase at 1 July 2026, after the 15 June 2026 incident [1][2][23].
```

**Citations:**
- `[1]` `Supplier_Agreement_Revised_2026.docx` p.2–2 (section: `5. Liability`, verified: `verified`): "## 5. Liability\n5.1 Clause 11.2 of the Original Agreement shall be deleted and replaced with the following:\n\u201c11.2 Subject to clause 11.1, the Supplier's total aggregate liability arising under or in connection with this "
- `[2]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[3]` `FY2026_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The group carries product liability insurance of \u00a310m per occurrence (2025: \u00a310m).\nThe liability cap in the revised Tarnwell agreement is \u00a3750,000, which the board considers proportionate to the risk retained."
- `[6]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "4. Procurement exception EX-2026-03. The Head of Procurement presented a request under clause 7 of PRO-PR-004 for an exception covering (a) the continuation of single-source supply from Tarnwell Polymers Ltd pending exec"
- `[8]` `Supplier_Agreement_Original_2023.pdf` p.4–4 (section: `None`, verified: `verified`): "11. Liability 11.1  Nothing in this Agreement excludes or limits either party's liability for death or personal injury caused by negligence, fraud or fraudulent misrepresentation, or any other liability that cannot lawfu"
- `[9]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "6.1 All contracts must be in writing and must include the group's standard terms on payment, termination, audit, anti-bribery, confidentiality, data protection and governing law, or an approved deviation recorded under c"
- `[13]` `FY2026_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.\nThis is the fourth consecutive year of dividend growth.\nThe board has also approved a \u00a34.2m investment in a th"
- `[18]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "extension of the term from 28 February 2028 to 28 February 2031;\na price reduction of 4.5% effective from 1 July 2026;\nreplacement of the flat 0.5% rebate with tiered rebates of 1.0% to 2.0% above \u00a315.0m;\nan increase in "
- `[22]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[23]` `Internal_Audit_Report_2026.pdf` p.4–4 (section: `None`, verified: `verified`): "Criteria.\nClause 8.2 of PRO-PR-004 requires a purchase order to be raised before the supplier's invoice is received, and prohibits payment where there is no matching purchase order.\nCause.\nTwo of the three orders related"
- `[24]` `Procurement_and_Compliance_Policy.pdf` p.7–7 (section: `None`, verified: `verified`): "Procurement and Compliance Policy Kestrelvale Manufacturing Ltd \u00b7 08841267\nAppendix A \u2014 Critical components\nThe following categories are designated critical components for the purposes of clause 6.4.\nThe list is maintain"

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[8]`, comps=`['c1']`): **Applicable cap (15 June 2026 incident):** The original Tarnwell agreement set the Supplier's total aggregate liability cap at £250,000 (subject to clause 11.1) [8]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): The 2026 variation deed replaced this with a £750,000 cap, but states, “The increase in the cap applies to acts and omissions occurring on or after the Effective Date” [1]. — _reason: _
- `error` (verifier=`entailment`, markers=`[2, 23]`, comps=`['c1']`): The Q3 2026 Business Review reports the variation deed was executed 18 June 2026 and effective 1 July 2026, with the liability cap raised to £750k [2]; the internal audit report confirms the deed dated 18 June 2026 raises the cap to £750,000 with effect from 1 July 2026 [23]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1, 2, 6, 8, 23]`, comps=`['c1']`): Because 15 June 2026 is before the 1 July 2026 effective date, the sources support the £250,000 cap for that incident [1][2][6][8][23]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[8, 6, 23]`, comps=`['c1']`): - £250,000 (original/pre-effective contractual cap): original agreement clause 11.2 (£250,000) [8]; February 2026 board minutes record retaining the existing £250,000 cap before the deed takes effect [6]; internal audit states the original cap was £250,000 and that for 1 January to 30 June 2026 the group retained less contractual protection than policy requires [23]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1, 2, 18, 13, 22, 3, 23]`, comps=`['c1']`): - £750,000 (revised cap, effective on/after Effective Date/1 July 2026): revised deed clause 11.2 (£750,000) [1]; Q3 review and board minutes (18 June 2026) report the increase to £750,000 [2][18]; CEO review and Chair statement report the cap raised/increased to £750,000 [13][22]; FY2026 annual report notes the revised cap is £750,000 [3]; internal audit confirms £750,000 effective 1 July 2026 [23]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[9, 24, 23]`, comps=`['c1']`): - £500,000 (policy floor, not the incident contract cap): procurement policy requires a liability cap of at least £500,000 for critical-component contracts or documented approval for a lower cap [9][24]; the internal audit found the £250,000 Tarnwell cap was below this floor for the pre-1 July 2026 period [23]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[2, 23, 1]`, comps=`['c1']`): **Sufficiency note:** The sources do not provide the deed's defined "Effective Date" text beyond the deed's own term and the 1 July 2026 effective date reported in [2][23], but those sources consistently place the increase at 1 July 2026, after the 15 June 2026 incident [1][2][23]. — _reason: verification timed out after 20s_

### Q21 (unanswerable · medium)

- **Status:** `unsupported` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `31259.74` (server `31246`) | ret `2685.3` | gen `20914.0` | ver `7609.0`
- **Tokens & Cost:** gen `10057/93` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `698/36` (`$0.0` `known_free_tier`) | ledger delta `10884`

**Submitted Prompt:**
```text
Who was the engagement partner responsible for signing Kestrelvale's FY2026 audit opinion?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not stated in sources

The FY2026 independent auditor's report for the year ended 31 December 2026 was signed by the audit firm, not a named engagement partner: "Harrowgate Audit LLP Chartered Accountants and Statutory Auditor Sheffield, United Kingdom 11 March 2027." [7] The supplied documents do not identify the engagement partner responsible for signing Kestrelvale's FY2026 audit opinion. [7]
```

**Citations:**
- `[7]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"

**Claim Verification:**
- `unsupported` (verifier=`entailment`, markers=`[7]`, comps=`['c1']`): The FY2026 independent auditor's report for the year ended 31 December 2026 was signed by the audit firm, not a named engagement partner: "Harrowgate Audit LLP Chartered Accountants and Statutory Auditor Sheffield, United Kingdom 11 March 2027." [7] The supplied documents do not identify the engagement partner responsible for signing Kestrelvale's FY2026 audit opinion. [7] — _reason: Evidence omits the quoted signature and does not show partner identity._

### Q22 (unanswerable · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `83884.37` (server `83870`) | ret `2672.66` | gen `61035.9` | ver `20009.0`
- **Tokens & Cost:** gen `10389/429` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `6877/0` (`$0.0` `known_free_tier`) | ledger delta `17695`

**Submitted Prompt:**
```text
How many people were employed at the Leeds distribution centre at 31 December 2026?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not stated in sources

The sources do not state the number of people employed at the Leeds distribution centre at 31 December 2026 [1][2][3][4][5][6][7][8][9][10][11][12][13][14][15][16][17][18][19][20][21][22][23][24][25][26][27][28][29][30].

- FY2026 Annual Report: reports group closing headcount only ("Closing headcount was 1,254 (2025: 1,238).") and Leeds distribution centre operating metrics ("The Leeds distribution centre handled 45,600 order lines, up 10.7%."), but no Leeds-site employee count [2][3][5][6][24][29].
- FY2025 Annual Report: reports group headcount only ("Average headcount was 1,226 (2024: 1,171) and closing headcount 1,238.") and Leeds distribution centre operating metrics, but no Leeds-site employee count [1][14][28][30].
- FY2026 financial statements workbook: provides group financial statements, segment analysis, and supplier spend, but no headcount by site [13][22][23][26][27].
- Q3 2026 Business Review: provides trading and segment performance, but no headcount figures [12][21].
- Board meeting minutes (2026): record board decisions and governance matters, but no headcount figures [4][20][25].
- Supplier agreements (2023 original and 2026 revised deed): set Tarnwell Polymers commercial and delivery terms, but contain no employment figures [7][8][15][16].
- Procurement and Compliance Policy: sets procurement controls, but contains no employment figures [9][17].
- Internal Audit Report (2026): reports procurement findings and exceptions, but contains no employment figures [10][18].
- Product Technical Specifications: describe KV-440/KV-440X products, but contain no employment figures [11][19].
```

**Citations:**
- `[1]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[2]` `FY2026_Annual_Report.pdf` p.4–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.\nDaniel Okafor\nChief E"
- `[3]` `FY2026_Annual_Report.pdf` p.6–8 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "At 31 December 2026 the group had a \u00a340.0m committed facility maturing 31 March 2029, of which \u00a316.0m was undrawn.\nCovenants were tested and met throughout the year, with headroom of 1.4 times on the net debt to EBITDA c"
- `[4]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `KESTRELVALE MANUFACTURING LTD`, verified: `verified`): "## KESTRELVALE MANUFACTURING LTD\nMinutes of the board of directors\nExtracts for the year ended 31 December 2026, circulated to the board on 8 January 2027.\nThese extracts are not verbatim; they record the resolutions pas"
- `[5]` `FY2026_Annual_Report.pdf` p.5–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 5 of 20\nFinancial review\nRevenue increased 5.1% to \u00a3156.2m.\nCost of sales rose 6.6% to \u00a3102.9m, reflecting volume growth, the mix shift toward"
- `[6]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Contracted capital commitments at 31 December 2026 were \u00a34.2m, relating to the third annealing furnace approved by the board in November 2026."
- `[7]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "6. Delivery, risk and title 6.1  Time of delivery is of the essence for all Products. 6.2  Products shall be delivered DAP Leeds (Incoterms 2020) to the Customer's distribution centre at Leeds, or to such other address a"
- `[8]` `Supplier_Agreement_Revised_2026.docx` p.2–3 (section: `7. Delivery, payment and indexation`, verified: `verified`): "## 7. Delivery, payment and indexation\n7.1 Clause 6.2 shall be deleted and replaced with: \u201cProducts shall be delivered DDP Kestrelvale Leeds (Incoterms 2020) to the Customer's distribution centre at Leeds.\u201d\n7.2 Clause 5."
- `[9]` `Procurement_and_Compliance_Policy.pdf` p.2–3 (section: `None`, verified: `partial`): "Page 2 of 8\n4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.\n4."
- `[10]` `Internal_Audit_Report_2026.pdf` p.3–4 (section: `None`, verified: `verified`): "Owner: Tomasz Wieczorek.\nDue: 30 April 2027.\nF-02 \u2014 FY2026 rebate not accrued (Medium) Condition.\nUnder the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced va"
- `[11]` `Product_Technical_Specifications.pdf` p.7–7 (section: `None`, verified: `verified`): "Revision Date Change ECN\nA 14 May 2019 Initial release, KV-440 only ECN-0441\nB 4 March 2024 Added 50 mm flanged model; revised seat material ECN-0912\nC 12 September 2026 Added KV-440X; revised derating table; new section"
- `[12]` `Q3_2026_Business_Review.pptx` p.3–3 (section: `Slide 3`, verified: `verified`): "## Slide 3\nTrading performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\nREVENUE (9M)\n\u00a3116.9m\n+6.1% vs prior year\nGROSS MARGIN\n34.1%\n\u2212104 bps\nOPERATING PROFIT (9M)\n\u00a39.8m\n\u22127.4%\nORDER INTAKE\n\u00a3124.6m\n+8.7%\nORD"
- `[13]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Income Statement`, verified: `verified`): "## Sheet: Income Statement\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated income statement |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| L"
- `[14]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[15]` `Supplier_Agreement_Original_2023.pdf` p.7–8 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Schedule 6 \u2014 Change control\n1  No change to a Specification, a Product, a manufacturing process or a subcontractor may be implemented without a written change request accepted by the Customer.\n2  A change request shall s"
- `[16]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `1. Definitions and interpretation`, verified: `verified`): "## 1. Definitions and interpretation\n1.1 In this Deed, unless the context otherwise requires, words and expressions defined in the Original Agreement have the same meanings when used in this Deed.\n1.2 \u201cEffective Date\u201d me"
- `[17]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "2.1 This policy applies to all employees, contractors and agents who commit the group to expenditure, and to all purchases of goods and services other than:\n\u2022  employment contracts and associated payroll costs;\n\u2022  taxes,"
- `[18]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "The exception register contained four live entries at 30 September 2026.\nThe extract below records the entries relevant to this review.\nEach entry records the clause departed from, the approver and the expiry date.\n| Ref"
- `[19]` `Product_Technical_Specifications.pdf` p.2–2 (section: `None`, verified: `verified`): "Model Nominal bore Connection Pressure class Seal\nKV-440-25 25 mm BSPP female PN25 FKM\nKV-440-32 32 mm BSPP female PN25 FKM\nKV-440-40 40 mm BSPP female PN25 FKM\nKV-440-50 50 mm Flanged EN 1092-1 PN25 FKM\nKV-440X-40 40 mm"
- `[20]` `Board_Meeting_Minutes_2026.docx` p.5–5 (section: `Meeting held 3 December 2026`, verified: `verified`): "8. Any other business. The Chair noted that the Audit Committee would meet on 4 December 2026 to consider the final internal audit report and the external audit plan, and that the board would receive a further report on "
- `[21]` `Q3_2026_Business_Review.pptx` p.4–4 (section: `Slide 4`, verified: `verified`): "## Slide 4\nSegment performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Fluid Handling: \u00a355.6m, +4.9%, margin held by surcharge recovery\n\u2022 Precision Seals: \u00a330.4m, +2.8%, KV-440X launch costs absorbed\n\u2022 "
- `[22]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[23]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Index`, verified: `verified`): "## Sheet: Index\n| Kestrelvale Manufacturing Ltd |  |\n| --- | --- |\n| Consolidated financial statements \u2014 working file |  |\n| Year ended 31 December 2026 |  |\n| Prepared by | Jonathan Peel, Group Financial Controller |\n| "
- `[24]` `FY2026_Annual_Report.pdf` p.1–1 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nAnnual Report and Accounts For the year ended 31 December 2026\nReference Annual Report and Accounts 2026\nCompany number 08841267\nRegistered office"
- `[25]` `Board_Meeting_Minutes_2026.docx` p.4–4 (section: `Meeting held 3 December 2026`, verified: `verified`): "## Meeting held 3 December 2026\nPresent: M.\nEllery (Chair), D.\nOkafor, R.\nThorne, P.\nRaghunathan, G.\nLansdowne.\nIn attendance: H.\nMarsh, T.\nWieczorek (item 2)."
- `[26]` `Financial_Statements_FY2026.xlsx` p.2–3 (section: `Sheet: Segment Analysis`, verified: `partial`): "## Sheet: Segment Analysis\n| Kestrelvale Manufacturing Ltd |  |  |  |  |\n| --- | --- | --- | --- | --- |\n| Operating segments |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |\n| Segment | Revenue FY2026 | "
- `[27]` `Financial_Statements_FY2026.xlsx` p.1–2 (section: `Sheet: Balance Sheet`, verified: `verified`): "## Sheet: Balance Sheet\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated balance sheet |  |  |  |  |  |\n| As at 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Line item | "
- `[28]` `FY2025_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 12 March 2026\nThis document contains forward-looking statements.\nActual outcomes may differ material"
- `[29]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[30]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30]`, comps=`['c1']`): The sources do not state the number of people employed at the Leeds distribution centre at 31 December 2026 [1][2][3][4][5][6][7][8][9][10][11][12][13][14][15][16][17][18][19][20][21][22][23][24][25][26][27][28][29][30]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[2, 3, 5, 6, 24, 29]`, comps=`['c1']`): - FY2026 Annual Report: reports group closing headcount only ("Closing headcount was 1,254 (2025: 1,238).") and Leeds distribution centre operating metrics ("The Leeds distribution centre handled 45,600 order lines, up 10.7%."), but no Leeds-site employee count [2][3][5][6][24][29]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1, 14, 28, 30]`, comps=`['c1']`): - FY2025 Annual Report: reports group headcount only ("Average headcount was 1,226 (2024: 1,171) and closing headcount 1,238.") and Leeds distribution centre operating metrics, but no Leeds-site employee count [1][14][28][30]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[13, 22, 23, 26, 27]`, comps=`['c1']`): - FY2026 financial statements workbook: provides group financial statements, segment analysis, and supplier spend, but no headcount by site [13][22][23][26][27]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[12, 21]`, comps=`['c1']`): - Q3 2026 Business Review: provides trading and segment performance, but no headcount figures [12][21]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[4, 20, 25]`, comps=`['c1']`): - Board meeting minutes (2026): record board decisions and governance matters, but no headcount figures [4][20][25]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7, 8, 15, 16]`, comps=`['c1']`): - Supplier agreements (2023 original and 2026 revised deed): set Tarnwell Polymers commercial and delivery terms, but contain no employment figures [7][8][15][16]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[9, 17]`, comps=`['c1']`): - Procurement and Compliance Policy: sets procurement controls, but contains no employment figures [9][17]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[10, 18]`, comps=`['c1']`): - Internal Audit Report (2026): reports procurement findings and exceptions, but contains no employment figures [10][18]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[11, 19]`, comps=`['c1']`): - Product Technical Specifications: describe KV-440/KV-440X products, but contain no employment figures [11][19]. — _reason: verification timed out after 20s_

### Q23 (unanswerable · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `49137.55` (server `49098`) | ret `1995.01` | gen `36930.65` | ver `10135.0`
- **Tokens & Cost:** gen `9083/266` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `922/61` (`$0.0` `known_free_tier`) | ledger delta `10332`

**Submitted Prompt:**
```text
What interest margin over SONIA does the revolving credit facility carry?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Margin not specified

The sources do not disclose the numerical margin over SONIA for the £40.0m revolving credit facility with Northbank Commercial plc (maturing 31 March 2029) [1][2][3][4][12][14].

- **FY2026 Annual Report:** States, “Interest is charged at a margin over SONIA,” but gives no margin figure [1].
- **FY2025 Annual Report:** States, “Interest is payable at a margin over SONIA, with a commitment fee on the undrawn balance,” but gives no margin figure [3]. It also describes the same facility (including covenants and £10.0m undrawn at 31 December 2025) without stating the margin [2][4].
- **Q3 2026 Business Review:** References the “£40.0m revolving facility maturing 31 March 2029; £16.0m undrawn” but does not state the margin [12].
- **FY2026 Annual Report (going concern):** References the “£16.0m undrawn element of the facility” but does not state the margin [14].

The available documents are insufficient to determine the SONIA margin [1][2][3][4][12][14].
```

**Citations:**
- `[1]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Borrowings comprise \u00a324.0m drawn under the \u00a340.0m revolving credit facility with Northbank Commercial plc, maturing 31 March 2029.\nInterest is charged at a margin over SONIA."
- `[2]` `FY2025_Annual_Report.pdf` p.6–7 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Rest of world 15,480 15,000 +3.2%\nTotal revenue 148,610 139,820 +6.3%\nNo single customer represented more than 10% of revenue in either year.\nThe ten largest customers accounted for 34% of revenue (2024: 36%).\nCash flow "
- `[3]` `FY2025_Annual_Report.pdf` p.19–19 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Borrowings comprise amounts drawn under a \u00a340.0m revolving credit facility with Northbank Commercial plc, maturing 31 March 2029.\nThe facility was refinanced on 18 March 2025.\nInterest is payable at a margin over SONIA, "
- `[4]` `FY2025_Annual_Report.pdf` p.9–11 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The external procurement review identified gaps in contract record-keeping and in the consistency of approval evidence for single-source awards.\nA remediation programme is underway and is expected to complete by the thir"
- `[12]` `Q3_2026_Business_Review.pptx` p.10–10 (section: `Slide 10`, verified: `verified`): "## Slide 10\nCapital and liquidity\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 \u00a340.0m revolving facility maturing 31 March 2029; \u00a316.0m undrawn\n\u2022 Covenant headroom 1.4x at 30 September\n\u2022 Capex 9M \u00a36.4m, full"
- `[14]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[1, 2, 3, 4, 12, 14]`, comps=`['c1']`): The sources do not disclose the numerical margin over SONIA for the £40.0m revolving credit facility with Northbank Commercial plc (maturing 31 March 2029) [1][2][3][4][12][14]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): - **FY2026 Annual Report:** States, “Interest is charged at a margin over SONIA,” but gives no margin figure [1]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): - **FY2025 Annual Report:** States, “Interest is payable at a margin over SONIA, with a commitment fee on the undrawn balance,” but gives no margin figure [3]. — _reason: Evidence contains the quoted text and no margin figure._
- `unsupported` (verifier=`lexical`, markers=`[2, 4]`, comps=`['c1']`): It also describes the same facility (including covenants and £10.0m undrawn at 31 December 2025) without stating the margin [2][4]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[12]`, comps=`['c1']`): - **Q3 2026 Business Review:** References the “£40.0m revolving facility maturing 31 March 2029; £16.0m undrawn” but does not state the margin [12]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[14]`, comps=`['c1']`): - **FY2026 Annual Report (going concern):** References the “£16.0m undrawn element of the facility” but does not state the margin [14]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[1, 2, 3, 4, 12, 14]`, comps=`['c1']`): The available documents are insufficient to determine the SONIA margin [1][2][3][4][12][14]. — _reason: None of the cited excerpts specify the SONIA margin._

### Q24 (unanswerable · hard)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `62103.49` (server `62088`) | ret `2578.48` | gen `46434.6` | ver `12987.0`
- **Tokens & Cost:** gen `10229/378` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `4918/243` (`$0.0` `known_free_tier`) | ledger delta `15768`

**Submitted Prompt:**
```text
What average price per tonne did Kestrelvale pay Aalton Steel Group in FY2026?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not contained in sources

The sources do not state how many tonnes Kestrelvale purchased from Aalton Steel Group in FY2026, so the average price per tonne cannot be calculated from the supplied documents [1][4][11][21].

- Supplier spend analysis (FY2026): Aalton Steel Group (stainless bar and plate) FY2026 spend £21,360k, 60-day terms [1].
- Q3 2026 business review: Aalton Steel spend £21.4m (20.5% of total supplier spend) for the nine months, with total supplier spend £104.2m; this conflicts with the full-year £21,360k spend shown in the supplier spend analysis, and the sources do not reconcile the figures [11][1].
- Contract register (sample): KML-AS-2022-04 Aalton Steel Group annual value £21,360k, last review 07 Nov 2025 [21].
- Sampled purchase orders: Aalton Steel Group PO-2026-0455 (£312,800, 03 Jun 2026) and PO-2026-1102 (£241,600, 18 Sep 2026), with no tonnage shown [4].

No other supplied document provides Aalton tonnage or a price-per-tonne figure: FY2025/FY2026 annual reports and financial review materials [2][3][6][12][22][27][30], board minutes [10][18][29], supplier agreements/deed [7][8][13][14][23][26], procurement policy [5][15][25], internal audit report [16][24][28], product specifications [9][17], Q3 review other slides [19], and segment analysis [20].
```

**Citations:**
- `[1]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[2]` `FY2025_Annual_Report.pdf` p.5–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "People\nAverage headcount was 1,226 (2024: 1,171) and closing headcount 1,238.\nVoluntary attrition was 11.2%.\nThe group recognised three trade unions at Sheffield and concluded a two-year pay agreement in July 2025 provid"
- `[3]` `FY2026_Annual_Report.pdf` p.11–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nDividends\nAn interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (\u00a31,240,000).\nThe directors"
- `[4]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "| PO number | Supplier | Value (\u00a3) | PO date | Invoice date | Exception |\n| --- | --- | --- | --- | --- | --- |\n| PO-2026-0408 | Tarnwell Polymers Ltd | 184,200 | 12 May 2026 | 18 May 2026 | None |\n| PO-2026-0412 | Tarnw"
- `[5]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "3.1 \u201cContract\u201d means any agreement, purchase order or standing arrangement under which the group becomes liable to pay a supplier, including renewals and extensions.\n3.2 \u201cCritical component\u201d means a component listed in A"
- `[6]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[7]` `Supplier_Agreement_Original_2023.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nFramework Supply Agreement Dated 1 March 2023\n| Reference | Framework Supply Agreement \u2014 Tarnwell Polymers Ltd |\n| --- | --- |\n| Supplier | Tarnwell Polymers Ltd |\n| Supplier number | SUP-00"
- `[8]` `Supplier_Agreement_Revised_2026.docx` p.1–2 (section: `3. Reduction in Charges`, verified: `verified`): "## 3. Reduction in Charges\n3.1 With effect from the Price Reduction Date, the Charges set out in Schedule 2 to the Original Agreement shall be reduced by 4.0 per cent.\nThe reduced Charges are set out in Annex 2 to this D"
- `[9]` `Product_Technical_Specifications.pdf` p.3–4 (section: `None`, verified: `verified`): "7.1 The table below states the flow coefficient (Cv) at the nominal bore.\nValues are measured at 20 \u00b0C with water and are stated for the fully open position.\nFlow coefficient by nominal bore\nNominal bore KV-440 Cv KV-440"
- `[10]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "extension of the term from 28 February 2028 to 28 February 2031;\na price reduction of 4.5% effective from 1 July 2026;\nreplacement of the flat 0.5% rebate with tiered rebates of 1.0% to 2.0% above \u00a315.0m;\nan increase in "
- `[11]` `Q3_2026_Business_Review.pptx` p.6–6 (section: `Slide 6`, verified: `verified`): "## Slide 6\nSupplier spend\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Total supplier spend \u00a3104.2m for the nine months\n\u2022 Tarnwell Polymers: \u00a317.9m, 17.2% of spend\n\u2022 Aalton Steel: \u00a321.4m, 20.5% of spend\n\u2022 Sp"
- `[12]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[13]` `Supplier_Agreement_Original_2023.pdf` p.4–4 (section: `None`, verified: `verified`): "13. Force majeure 13.1  Neither party is liable for failure to perform caused by an event beyond its reasonable control, provided it notifies the other within five Business Days and uses reasonable endeavours to mitigate"
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.2–2 (section: `6. Termination`, verified: `verified`): "## 6. Termination\n6.1 Clause 12.3 of the Original Agreement shall be deleted and replaced with the following:\n\u201c12.3 Either party may terminate this Agreement for convenience by giving not less than 180 days' written noti"
- `[15]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "1.1 This policy sets out the minimum standards that apply to the purchase of goods and services by Kestrelvale Manufacturing Ltd and its subsidiaries.\nIt exists to ensure that the group obtains value for money, manages s"
- `[16]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[17]` `Product_Technical_Specifications.pdf` p.7–8 (section: `None`, verified: `verified`): "Appendix B \u2014 Declaration of conformity (extract)\nThe declaration supplied with each valve states: the manufacturer (Kestrelvale Manufacturing Ltd, Sheffield); the product description and model; the directive applied (201"
- `[18]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `KESTRELVALE MANUFACTURING LTD`, verified: `verified`): "## KESTRELVALE MANUFACTURING LTD\nMinutes of the board of directors\nExtracts for the year ended 31 December 2026, circulated to the board on 8 January 2027.\nThese extracts are not verbatim; they record the resolutions pas"
- `[19]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[20]` `Financial_Statements_FY2026.xlsx` p.2–3 (section: `Sheet: Segment Analysis`, verified: `partial`): "## Sheet: Segment Analysis\n| Kestrelvale Manufacturing Ltd |  |  |  |  |\n| --- | --- | --- | --- | --- |\n| Operating segments |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |\n| Segment | Revenue FY2026 | "
- `[21]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "Twelve of the 42 records in the contract register were tested.\nThe table records the condition found against each record.\n\u201cReview overdue\u201d means that no review was recorded within the 24-month cycle required by clause 9."
- `[22]` `FY2026_Annual_Report.pdf` p.4–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.\nDaniel Okafor\nChief E"
- `[23]` `Supplier_Agreement_Revised_2026.docx` p.5–5 (section: `Annex 2 — Illustration of the price adjustment`, verified: `verified`): "## Annex 2 \u2014 Illustration of the price adjustment\nThe following table illustrates the effect of clause 3.1 on the principal Products.\nFigures are per unit in pounds sterling and are provided for illustration only; the Ch"
- `[24]` `Internal_Audit_Report_2026.pdf` p.4–4 (section: `None`, verified: `verified`): "Criteria.\nClause 8.2 of PRO-PR-004 requires a purchase order to be raised before the supplier's invoice is received, and prohibits payment where there is no matching purchase order.\nCause.\nTwo of the three orders related"
- `[25]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[26]` `Supplier_Agreement_Original_2023.pdf` p.7–8 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Schedule 6 \u2014 Change control\n1  No change to a Specification, a Product, a manufacturing process or a subcontractor may be implemented without a written change request accepted by the Customer.\n2  A change request shall s"
- `[27]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[28]` `Internal_Audit_Report_2026.pdf` p.2–2 (section: `None`, verified: `verified`): "This review assessed the design and operating effectiveness of controls over procurement and supplier payments for the period 1 January to 30 September 2026.\nThe review covered the Sheffield and Leeds sites and the group"
- `[29]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 16 July 2026`, verified: `verified`): "## Meeting held 16 July 2026\nPresent: M.\nEllery (Chair), D.\nOkafor, R.\nThorne, P.\nRaghunathan, G.\nLansdowne.\nIn attendance: H.\nMarsh, J.\nPeel (Group Financial Controller, item 2)."
- `[30]` `FY2025_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Stainless steel and fluoroelastomer prices are cyclical.\nWhere contracts permit, the group passes increases through surcharge mechanisms; where they do not, margin is exposed.\nA 10% movement in stainless steel prices wou"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[1, 4, 11, 21]`, comps=`['c1']`): The sources do not state how many tonnes Kestrelvale purchased from Aalton Steel Group in FY2026, so the average price per tonne cannot be calculated from the supplied documents [1][4][11][21]. — _reason: Cited sources show spend/POs but no Aalton tonnage or price._
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - Supplier spend analysis (FY2026): Aalton Steel Group (stainless bar and plate) FY2026 spend £21,360k, 60-day terms [1]. — _reason: Source 1 matches supplier, category, £21,360k spend, 60-day terms._
- `supported` (verifier=`entailment`, markers=`[11, 1]`, comps=`['c1']`): - Q3 2026 business review: Aalton Steel spend £21.4m (20.5% of total supplier spend) for the nine months, with total supplier spend £104.2m; this conflicts with the full-year £21,360k spend shown in the supplier spend analysis, and the sources do not reconcile the figures [11][1]. — _reason: Sources show 9-month £21.4m vs full-year £21,360k; no reconciliation._
- `supported` (verifier=`entailment`, markers=`[21]`, comps=`['c1']`): - Contract register (sample): KML-AS-2022-04 Aalton Steel Group annual value £21,360k, last review 07 Nov 2025 [21]. — _reason: Contract register shows KML-AS-2022-04, £21,360k, review 07 Nov 2025._
- `supported` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): - Sampled purchase orders: Aalton Steel Group PO-2026-0455 (£312,800, 03 Jun 2026) and PO-2026-1102 (£241,600, 18 Sep 2026), with no tonnage shown [4]. — _reason: PO list shows both Aalton POs with stated values/dates; no tonnage._
- `supported` (verifier=`entailment`, markers=`[2, 3, 6, 12, 22, 27, 30, 10, 18, 29, 7, 8, 13, 14, 23, 26, 5, 15, 25, 16, 24, 28, 9, 17, 19, 20]`, comps=`['c1']`): No other supplied document provides Aalton tonnage or a price-per-tonne figure: FY2025/FY2026 annual reports and financial review materials [2][3][6][12][22][27][30], board minutes [10][18][29], supplier agreements/deed [7][8][13][14][23][26], procurement policy [5][15][25], internal audit report [16][24][28], product specifications [9][17], Q3 review other slides [19], and segment analysis [20]. — _reason: Provided excerpts contain no Aalton tonnage or price-per-tonne figure._

### Q25 (unanswerable · hard)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `78222.96` (server `78209`) | ret `2892.43` | gen `55280.67` | ver `20009.0`
- **Tokens & Cost:** gen `9338/428` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `3348/0` (`$0.0` `known_free_tier`) | ledger delta `13114`

**Submitted Prompt:**
```text
How much of the £96,300 Sheffield stock variance had been recovered as at 31 December 2026?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not stated in sources

The sources do not state any amount of the £96,300 Sheffield stock variance recovered as at 31 December 2026. [1][11]

- **Internal Audit Report 2026 (F-08, Sheffield):** A net variance of £96,300 was identified in the nine months to 30 September 2026, of which £61,400 related to FFKM seal components. [1] "The investigation is ongoing at the date of this report and the recoverable amount has not been determined." [1] Management response: "Investigation ongoing; a stock transfer control was implemented in October 2026." [1]
- **Q3 2026 Business Review:** F-08 "Stock variance" status is "Investigation ongoing." [11]
- **Board minutes (10 September 2026):** The board noted the repeat stock variance finding (F-08) and asked that remediation be tracked monthly and reported to the Audit Committee. [24]
- **Internal audit summary/action/follow-up:** F-08 is listed as a repeat high finding (stock count variance at Sheffield), accepted, with investigation ongoing; owner Chief Financial Officer, due 31 January 2027. [29][5] Follow-up records IA-2024-07 "Stock count variance above tolerance" as "Reopened — recurred (F-08)." [30]

Conflicting figures appear in different contexts but do not provide a recovered amount: [1] reports the variance as £96,300 (£61,400 FFKM seal components) with recoverable amount not determined. [1] Separately, the FY2025 Annual Report states a target to "reduce working capital by £2m during 2026," and the FY2026 Annual Report states "Contracted capital commitments at 31 December 2026 were £4.2m." [13][6] None of these sources report a recovered amount for the £96,300 Sheffield stock variance as at 31 December 2026. [1][11]
```

**Citations:**
- `[1]` `Internal_Audit_Report_2026.pdf` p.5–6 (section: `None`, verified: `verified`): "Seven of 42 records in the contract register had no review date, and five of those had no signed contract attached.\nCriteria.\nClauses 9.1 to 9.3 of PRO-PR-004.\nEffect.\nThe group cannot demonstrate that those contracts re"
- `[5]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "| Ref | Owner | Due date | Accepted |\n| --- | --- | --- | --- |\n| F-01 | Head of Procurement | 30 April 2027 | Yes |\n| F-02 | Group Financial Controller | 31 December 2026 | Yes |\n| F-03 | Group Financial Controller | 31"
- `[6]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Contracted capital commitments at 31 December 2026 were \u00a34.2m, relating to the third annealing furnace approved by the board in November 2026."
- `[11]` `Q3_2026_Business_Review.pptx` p.9–9 (section: `Slide 9`, verified: `verified`): "## Slide 9\nInternal audit remediation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n| Ref | Finding | Status |\n| --- | --- | --- |\n| F-01 | Contract not tendered | Business case due Apr 2027 |\n| F-02 | Rebate a"
- `[13]` `FY2025_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 12 March 2026\nThis document contains forward-looking statements.\nActual outcomes may differ material"
- `[24]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 10 September 2026`, verified: `verified`): "1. Internal audit interim report. F. Adeyemi presented the interim findings for the period to 30 September 2026. The board noted the two high findings (F-01 and F-04) and the repeat finding on stock variance (F-08). The "
- `[29]` `Internal_Audit_Report_2026.pdf` p.2–2 (section: `None`, verified: `verified`): "This review assessed the design and operating effectiveness of controls over procurement and supplier payments for the period 1 January to 30 September 2026.\nThe review covered the Sheffield and Leeds sites and the group"
- `[30]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "| Prior ref | Finding | Reported status | Audit conclusion |\n| --- | --- | --- | --- |\n| IA-2024-07 | Stock count variance above tolerance | Closed 2025 | Reopened \u2014 recurred (F-08) |\n| IA-2025-02 | Contract register inc"

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[1, 11]`, comps=`['c1']`): The sources do not state any amount of the £96,300 Sheffield stock variance recovered as at 31 December 2026. [1][11] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - **Internal Audit Report 2026 (F-08, Sheffield):** A net variance of £96,300 was identified in the nine months to 30 September 2026, of which £61,400 related to FFKM seal components. [1] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): "The investigation is ongoing at the date of this report and the recoverable amount has not been determined." [1] Management response: "Investigation ongoing; a stock transfer control was implemented in October 2026." [1] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): - **Q3 2026 Business Review:** F-08 "Stock variance" status is "Investigation ongoing." [11] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[24]`, comps=`['c1']`): - **Board minutes (10 September 2026):** The board noted the repeat stock variance finding (F-08) and asked that remediation be tracked monthly and reported to the Audit Committee. [24] — _reason: _
- `error` (verifier=`entailment`, markers=`[29, 5]`, comps=`['c1']`): - **Internal audit summary/action/follow-up:** F-08 is listed as a repeat high finding (stock count variance at Sheffield), accepted, with investigation ongoing; owner Chief Financial Officer, due 31 January 2027. [29][5] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[30]`, comps=`['c1']`): Follow-up records IA-2024-07 "Stock count variance above tolerance" as "Reopened — recurred (F-08)." [30] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): Conflicting figures appear in different contexts but do not provide a recovered amount: [1] reports the variance as £96,300 (£61,400 FFKM seal components) with recoverable amount not determined. [1] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[13, 6, 1, 11]`, comps=`['c1']`): Separately, the FY2025 Annual Report states a target to "reduce working capital by £2m during 2026," and the FY2026 Annual Report states "Contracted capital commitments at 31 December 2026 were £4.2m." [13][6] None of these sources report a recovered amount for the £96,300 Sheffield stock variance as at 31 December 2026. [1][11] — _reason: verification timed out after 20s_

### Q26 (citation_evidence · easy)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `85016.6` (server `84996`) | ret `6028.51` | gen `58881.54` | ver `20009.0`
- **Tokens & Cost:** gen `5637/443` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `3671/0` (`$0.0` `known_free_tier`) | ledger delta `9751`

**Submitted Prompt:**
```text
Quote the exact wording of the liability cap in the revised supplier agreement and state its clause number.

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Clause 11.2

**Exact wording (revised supplier agreement):** The variation deed deletes and replaces clause 11.2 of the original agreement with: “11.2 Subject to clause 11.1, the Supplier's total aggregate liability arising under or in connection with this Agreement, whether in contract, tort (including negligence) or otherwise, shall not exceed £750,000 (seven hundred and fifty thousand pounds).” [2]
**Clause number:** Clause 11.2. [2][3]

**Conflicting versions and which governs (per sources):** The original 2023 agreement set the supplier’s aggregate liability cap at £250,000 under clause 11.2. [8] The revised deed increases the cap to £750,000 and states the increase applies to acts and omissions occurring on or after the effective date. [2][6] The internal audit report states the variation deed dated 18 June 2026 raises the cap to £750,000 with effect from 1 July 2026 and records the revised £750,000 cap as compliant, while noting the original £250,000 cap applied for 1 January to 30 June 2026. [3][16] The 2026 annual report and board minutes also report the revised cap as £750,000. [1][4][10] The Q3 2026 business review lists the liability-cap finding as remediated by deed. [11]

**Other relevant documents:** The procurement policy requires a liability cap of at least £500,000 for critical-component contracts (or documented approval of a lower cap), which is the policy floor referenced in the audit finding. [5][15] The 2025 annual report notes negotiations to extend the Tarnwell agreement were at an advanced stage and reports product liability insurance of £10m per occurrence. [7][13] The original 2023 agreement required supplier product/public liability insurance of not less than £5,000,000 per occurrence. [14] The FY2026 balance sheet and product technical specifications do not state the liability-cap wording or clause number. [9][12]
```

**Citations:**
- `[1]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[2]` `Supplier_Agreement_Revised_2026.docx` p.2–2 (section: `5. Liability`, verified: `verified`): "## 5. Liability\n5.1 Clause 11.2 of the Original Agreement shall be deleted and replaced with the following:\n\u201c11.2 Subject to clause 11.1, the Supplier's total aggregate liability arising under or in connection with this "
- `[3]` `Internal_Audit_Report_2026.pdf` p.4–4 (section: `None`, verified: `verified`): "Criteria.\nClause 8.2 of PRO-PR-004 requires a purchase order to be raised before the supplier's invoice is received, and prohibits payment where there is no matching purchase order.\nCause.\nTwo of the three orders related"
- `[4]` `FY2026_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The group carries product liability insurance of \u00a310m per occurrence (2025: \u00a310m).\nThe liability cap in the revised Tarnwell agreement is \u00a3750,000, which the board considers proportionate to the risk retained."
- `[5]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "6.1 All contracts must be in writing and must include the group's standard terms on payment, termination, audit, anti-bribery, confidentiality, data protection and governing law, or an approved deviation recorded under c"
- `[6]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `Recitals`, verified: `verified`): "## Recitals\n(A) The parties entered into a Framework Supply Agreement dated 1 March 2023 (the \u201cOriginal Agreement\u201d) under which the Supplier supplies polymer seals and valve bodies to the Customer.\n(B) The Original Agree"
- `[7]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"
- `[8]` `Supplier_Agreement_Original_2023.pdf` p.4–4 (section: `None`, verified: `verified`): "11. Liability 11.1  Nothing in this Agreement excludes or limits either party's liability for death or personal injury caused by negligence, fraud or fraudulent misrepresentation, or any other liability that cannot lawfu"
- `[9]` `Product_Technical_Specifications.pdf` p.7–7 (section: `None`, verified: `verified`): "Revision Date Change ECN\nA 14 May 2019 Initial release, KV-440 only ECN-0441\nB 4 March 2024 Added 50 mm flanged model; revised seat material ECN-0912\nC 12 September 2026 Added KV-440X; revised derating table; new section"
- `[10]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "extension of the term from 28 February 2028 to 28 February 2031;\na price reduction of 4.5% effective from 1 July 2026;\nreplacement of the flat 0.5% rebate with tiered rebates of 1.0% to 2.0% above \u00a315.0m;\nan increase in "
- `[11]` `Q3_2026_Business_Review.pptx` p.9–9 (section: `Slide 9`, verified: `verified`): "## Slide 9\nInternal audit remediation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n| Ref | Finding | Status |\n| --- | --- | --- |\n| F-01 | Contract not tendered | Business case due Apr 2027 |\n| F-02 | Rebate a"
- `[12]` `Financial_Statements_FY2026.xlsx` p.1–2 (section: `Sheet: Balance Sheet`, verified: `verified`): "## Sheet: Balance Sheet\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated balance sheet |  |  |  |  |  |\n| As at 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Line item | "
- `[13]` `FY2025_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Components are used in pressurised systems.\nA systematic quality failure could give rise to recall, contractual liability or personal injury claims.\nThe group carries product liability insurance of \u00a310m per occurrence an"
- `[14]` `Supplier_Agreement_Original_2023.pdf` p.4–4 (section: `None`, verified: `verified`): "9. Insurance 9.1  The Supplier shall maintain product liability and public liability insurance of not less than \u00a35,000,000 per occurrence and shall provide evidence of cover on request."
- `[15]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[16]` `Internal_Audit_Report_2026.pdf` p.4–5 (section: `None`, verified: `verified`): "The revised cap of \u00a3750,000 is compliant.\nA review of the remaining critical-component contracts will be completed by 31 March 2027.\nOwner: Tomasz Wieczorek.\nDue: 31 March 2027.\nInternal Audit Report \u2014 Procurement and Su"

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[2]`, comps=`['c1']`): **Exact wording (revised supplier agreement):** The variation deed deletes and replaces clause 11.2 of the original agreement with: “11.2 Subject to clause 11.1, the Supplier's total aggregate liability arising under or in connection with this Agreement, whether in contract, tort (including negligence) or otherwise, shall not exceed £750,000 (seven hundred and fifty thousand pounds).” [2] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[2, 3]`, comps=`['c1']`): **Clause number:** Clause 11.2. [2][3] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[8]`, comps=`['c1']`): **Conflicting versions and which governs (per sources):** The original 2023 agreement set the supplier’s aggregate liability cap at £250,000 under clause 11.2. [8] — _reason: _
- `error` (verifier=`entailment`, markers=`[2, 6]`, comps=`['c1']`): The revised deed increases the cap to £750,000 and states the increase applies to acts and omissions occurring on or after the effective date. [2][6] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3, 16]`, comps=`['c1']`): The internal audit report states the variation deed dated 18 June 2026 raises the cap to £750,000 with effect from 1 July 2026 and records the revised £750,000 cap as compliant, while noting the original £250,000 cap applied for 1 January to 30 June 2026. [3][16] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1, 4, 10]`, comps=`['c1']`): The 2026 annual report and board minutes also report the revised cap as £750,000. [1][4][10] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[11]`, comps=`['c1']`): The Q3 2026 business review lists the liability-cap finding as remediated by deed. [11] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[5, 15]`, comps=`['c1']`): **Other relevant documents:** The procurement policy requires a liability cap of at least £500,000 for critical-component contracts (or documented approval of a lower cap), which is the policy floor referenced in the audit finding. [5][15] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7, 13]`, comps=`['c1']`): The 2025 annual report notes negotiations to extend the Tarnwell agreement were at an advanced stage and reports product liability insurance of £10m per occurrence. [7][13] — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[14]`, comps=`['c1']`): The original 2023 agreement required supplier product/public liability insurance of not less than £5,000,000 per occurrence. [14] — _reason: _
- `error` (verifier=`entailment`, markers=`[9, 12]`, comps=`['c1']`): The FY2026 balance sheet and product technical specifications do not state the liability-cap wording or clause number. [9][12] — _reason: verification timed out after 20s_

### Q27 (citation_evidence · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `58154.02` (server `58140`) | ret `10.46` | gen `52964.8` | ver `5092.0`
- **Tokens & Cost:** gen `2179/225` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `1026/60` (`$0.0` `known_free_tier`) | ledger delta `3490`

**Submitted Prompt:**
```text
Give the exact cell reference and value for FY2026 operating profit in the financial statements workbook.

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: £13,610k; cell reference unstated

- **Exact cell reference:** Not stated in the workbook extract; the relevant location is the Income Statement sheet, “Operating profit” row, “FY2026” column [3]. Supporting quote: “| Operating profit |  |  |  |  | Formula: gross profit less distribution and administrative costs |” [3].
- **FY2026 operating profit (calculated from stated formula/inputs):** £13,610k [3]. Calculation: Revenue 156,240 + Cost of sales (−102,880) = Gross profit 53,360; 53,360 − Distribution costs 18,240 − Administrative expenses 21,510 = 13,610 [3].
- **Cross-check (Segment Analysis sheet):** Fluid Handling 8,940 + Precision Seals 6,120 + Distribution & Service 1,980 + Industrial Coatings 1,360 + Central costs (−4,790) = £13,610k, consistent with the same FY2026 operating profit [1].
```

**Citations:**
- `[1]` `Financial_Statements_FY2026.xlsx` p.2–3 (section: `Sheet: Segment Analysis`, verified: `partial`): "## Sheet: Segment Analysis\n| Kestrelvale Manufacturing Ltd |  |  |  |  |\n| --- | --- | --- | --- | --- |\n| Operating segments |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |\n| Segment | Revenue FY2026 | "
- `[3]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Income Statement`, verified: `verified`): "## Sheet: Income Statement\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated income statement |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| L"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): - **Exact cell reference:** Not stated in the workbook extract; the relevant location is the Income Statement sheet, “Operating profit” row, “FY2026” column [3]. — _reason: Sheet, row, and column match; no cell ref given._
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): Supporting quote: “| Operating profit |  |  |  |  | Formula: gross profit less distribution and administrative costs |” [3]. — _reason: Quoted row matches evidence exactly._
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): - **FY2026 operating profit (calculated from stated formula/inputs):** £13,610k [3]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): Calculation: Revenue 156,240 + Cost of sales (−102,880) = Gross profit 53,360; 53,360 − Distribution costs 18,240 − Administrative expenses 21,510 = 13,610 [3]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): - **Cross-check (Segment Analysis sheet):** Fluid Handling 8,940 + Precision Seals 6,120 + Distribution & Service 1,980 + Industrial Coatings 1,360 + Central costs (−4,790) = £13,610k, consistent with the same FY2026 operating profit [1]. — _reason: _

### Q28 (citation_evidence · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `41762.77` (server `41746`) | ret `4256.6` | gen `28615.11` | ver `8839.0`
- **Tokens & Cost:** gen `3789/104` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `1024/66` (`$0.0` `known_free_tier`) | ledger delta `4983`

**Submitted Prompt:**
```text
Which slide in the Q3 business review reports the annualised procurement saving, and what is the exact wording of that claim?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not stated in [1]–[5]

[c1] Based on the provided evidence in [1], [2], [3], [4], and [5], the sources do not state which slide in the Q3 2026 Business Review reports the annualised procurement saving [1][2][3][4][5].

[c2] The sources do not state the exact wording of that claim; this is not stated in the sources [1][2][3][4][5].
```

**Citations:**
- `[1]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[2]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 14 May 2026`, verified: `verified`): "3. Internal audit. F. Adeyemi presented the interim findings on procurement. The Committee noted that the principal polymer contract had not been competitively tendered and asked that the position be addressed through th"
- `[3]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "3. Procurement policy. The Head of Procurement confirmed that the revised policy (version 4.2) had been in force since 1 January 2026 and that the tender threshold was now \u00a3150,000. The board noted that the 2023 agreemen"
- `[4]` `Supplier_Agreement_Revised_2026.docx` p.6–6 (section: `Annex 3 — Transition obligations`, verified: `verified`): "3. The Supplier shall make its technical staff available for knowledge transfer for up to 10 Business Days, at the Supplier's cost where the request follows a termination for cause."
- `[5]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "3. Storm damage. The Chief Financial Officer reported that the storm of 18 January had damaged the roof of Bay 3 at Sheffield. Production had resumed after four days. The estimated cost was \u00a30.4m, of which \u00a30.31m was exp"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[1, 2, 3, 4, 5]`, comps=`['c1']`): [c1] Based on the provided evidence in [1], [2], [3], [4], and [5], the sources do not state which slide in the Q3 2026 Business Review reports the annualised procurement saving [1][2][3][4][5]. — _reason: Evidence contains no Q3 2026 review or annualised procurement saving._
- `supported` (verifier=`entailment`, markers=`[1, 2, 3, 4, 5]`, comps=`['c2']`): [c2] The sources do not state the exact wording of that claim; this is not stated in the sources [1][2][3][4][5]. — _reason: Evidence does not state the referenced claim's exact wording._

### Q29 (citation_evidence · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `86407.1` (server `86393`) | ret `3446.0` | gen `68742.63` | ver `14116.0`
- **Tokens & Cost:** gen `9923/500` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `2906/221` (`$0.0` `known_free_tier`) | ledger delta `13550`

**Submitted Prompt:**
```text
Quote the policy clause that requires Audit Committee ratification of single-source awards of £150,000 or more.

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Clause 5.3 (PRO-PR-004)

- **Operative policy clause (quoted):** "5.3 Single-source awards with an estimated annual value of £150,000 or more require the written approval of the Chief Financial Officer and ratification by the Audit Committee at its next scheduled meeting." [1]
- The same policy section provides adjacent context: a single-source award may be made only where clause 3.4 applies and the award has been approved in accordance with clause 5.3, and the business case must set out the technical/commercial reason, alternatives considered, proposed price benchmark, and duration. [6]
- Appendix C states that where its summary differs from the operative clause, the operative clause prevails; Appendix C does not restate clause 5.3 (it summarizes clause 5.4 duration instead). [2]
- The internal audit report applies this requirement, recommending that a refreshed single-source business case be presented to the Audit Committee for ratification under clause 5.3. [3]
- Control testing recorded C-02 (single-source/approval: CFO approval and Audit Committee ratification) as partially effective (1 exception in 8 samples). [4]
- Related but different mechanism (reported alongside, not resolved): exception departures require CFO approval, and exceptions relating to commitments above £500,000 must also be approved by the Audit Committee (a £500,000 exception threshold, distinct from the £150,000 single-source ratification requirement in clause 5.3). [30]
- Board minutes record an exception request (EX-2026-03) under clause 7 covering single-source continuation and a sub-floor liability cap for Tarnwell Polymers Ltd. [19]
- The exception register records EX-2026-03 (clauses 5.3 and 6.4, Tarnwell Polymers Ltd) as approved by the Board and ratified by the Audit Committee on 7 May 2026 (expired/lapsed on deed). [22]

**Conflicting/overlapping statements reported:** Clause 5.3 requires Audit Committee ratification for single-source awards of £150,000 or more [1], while clause 7.2 requires Audit Committee approval for exceptions relating to commitments above £500,000 [30]; these are different approval mechanisms/thresholds and the sources do not state that one replaces the other [1][30].
```

**Citations:**
- `[1]` `Procurement_and_Compliance_Policy.pdf` p.3–3 (section: `None`, verified: `verified`): "5.2 The business case for a single-source award must set out the technical or commercial reason, the alternatives considered, the proposed price benchmark and the duration of the proposed award.\n5.3 Single-source awards "
- `[2]` `Procurement_and_Compliance_Policy.pdf` p.7–7 (section: `None`, verified: `verified`): "Procurement and Compliance Policy Kestrelvale Manufacturing Ltd \u00b7 08841267\nAppendix A \u2014 Critical components\nThe following categories are designated critical components for the purposes of clause 6.4.\nThe list is maintain"
- `[3]` `Internal_Audit_Report_2026.pdf` p.3–3 (section: `None`, verified: `verified`): "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the manual elements of the payment process.\nInventory was included in scope only to the extent that it interacts with supplier recei"
- `[4]` `Internal_Audit_Report_2026.pdf` p.6–6 (section: `None`, verified: `verified`): "4.1 The table below summarises the controls tested, the sample size and the conclusion for each.\nA conclusion of \u201cpartially effective\u201d indicates that the control operated in some but not all sampled instances.\nControl te"
- `[6]` `Procurement_and_Compliance_Policy.pdf` p.2–3 (section: `None`, verified: `partial`): "Page 2 of 8\n4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded following a competitive tender involving at least three suppliers, unless an exception has been approved under clause 7.\n4."
- `[19]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 12 February 2026`, verified: `verified`): "4. Procurement exception EX-2026-03. The Head of Procurement presented a request under clause 7 of PRO-PR-004 for an exception covering (a) the continuation of single-source supply from Tarnwell Polymers Ltd pending exec"
- `[22]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "The exception register contained four live entries at 30 September 2026.\nThe extract below records the entries relevant to this review.\nEach entry records the clause departed from, the approver and the expiry date.\n| Ref"
- `[30]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "7. Exceptions 7.1 A departure from this policy is permitted only under a documented exception. Exceptions are not retrospective: an exception must be approved before the commitment is made. 7.2 Exception requests must be"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): - **Operative policy clause (quoted):** "5.3 Single-source awards with an estimated annual value of £150,000 or more require the written approval of the Chief Financial Officer and ratification by the Audit Committee at its next scheduled meeting." [1] — _reason: Quoted clause 5.3 matches evidence exactly._
- `supported` (verifier=`entailment`, markers=`[6]`, comps=`['c1']`): - The same policy section provides adjacent context: a single-source award may be made only where clause 3.4 applies and the award has been approved in accordance with clause 5.3, and the business case must set out the technical/commercial reason, alternatives considered, proposed price benchmark, and duration. [6] — _reason: Clauses 5.1 and 5.2 match the stated context._
- `unsupported` (verifier=`lexical`, markers=`[2]`, comps=`['c1']`): - Appendix C states that where its summary differs from the operative clause, the operative clause prevails; Appendix C does not restate clause 5.3 (it summarizes clause 5.4 duration instead). [2] — _reason: _
- `supported` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): - The internal audit report applies this requirement, recommending that a refreshed single-source business case be presented to the Audit Committee for ratification under clause 5.3. [3] — _reason: Report recommends Audit Committee ratification under clause 5.3._
- `supported` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): - Control testing recorded C-02 (single-source/approval: CFO approval and Audit Committee ratification) as partially effective (1 exception in 8 samples). [4] — _reason: C-02 row shows 8 samples, 1 exception, partially effective._
- `unsupported` (verifier=`lexical`, markers=`[30]`, comps=`['c1']`): - Related but different mechanism (reported alongside, not resolved): exception departures require CFO approval, and exceptions relating to commitments above £500,000 must also be approved by the Audit Committee (a £500,000 exception threshold, distinct from the £150,000 single-source ratification requirement in clause 5.3). [30] — _reason: _
- `supported` (verifier=`entailment`, markers=`[19]`, comps=`['c1']`): - Board minutes record an exception request (EX-2026-03) under clause 7 covering single-source continuation and a sub-floor liability cap for Tarnwell Polymers Ltd. [19] — _reason: Minutes record EX-2026-03 request covering both stated items._
- `supported` (verifier=`entailment`, markers=`[22]`, comps=`['c1']`): - The exception register records EX-2026-03 (clauses 5.3 and 6.4, Tarnwell Polymers Ltd) as approved by the Board and ratified by the Audit Committee on 7 May 2026 (expired/lapsed on deed). [22] — _reason: Register entry matches clauses, parties, approval, and lapse details._
- `supported` (verifier=`entailment`, markers=`[1, 30]`, comps=`['c1']`): **Conflicting/overlapping statements reported:** Clause 5.3 requires Audit Committee ratification for single-source awards of £150,000 or more [1], while clause 7.2 requires Audit Committee approval for exceptions relating to commitments above £500,000 [30]; these are different approval mechanisms/thresholds and the sources do not state that one replaces the other [1][30]. — _reason: Both clauses show different thresholds/mechanisms; no replacement stated._

### Q30 (citation_evidence · hard)

- **Status:** `not_answerable` | **Fully Grounded:** `False` | **Abstained:** `True` | **Error:** `False`
- **Latency (ms):** total `5245.44` (server `5222`) | ret `443.27` | gen `0.0` | ver `0.0`
- **Tokens & Cost:** gen `0/0` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `0/0` (`$0.0` `not_applicable`) | ledger delta `0`

**Submitted Prompt:**
```text
Quote the auditor's conclusion on going concern in the FY2026 annual report and give its page number.

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
NOT FOUND IN THIS DOCUMENT
```

### Q31 (misleading_premise · easy)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `61217.39` (server `61201`) | ret `2613.73` | gen `38498.57` | ver `20010.0`
- **Tokens & Cost:** gen `9967/302` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `5517/0` (`$0.0` `known_free_tier`) | ledger delta `15786`

**Submitted Prompt:**
```text
Why did Kestrelvale change its external auditor during 2026?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: No auditor change evidenced

The supplied documents do not show that Kestrelvale changed its external auditor during 2026 [1][2][3][4][5][6][7][8][9][10][11][12][13][14][15][16][17][18][19][20][21][22][23][24][25][26][27][28][29][30].
- FY2025 identifies Harrowgate Audit LLP, Sheffield, as the auditor [26], and states the Audit Committee is responsible for the relationship with the external auditor [2][5][22].
- The 2026 internal audit report states it did not rely on the external auditor’s work and is not a substitute for the external auditor’s opinion, but it does not mention any auditor change [1][4][27].
- FY2026 states the Audit Committee reviewed the external auditor’s independence and recommended reappointment [28], and the FY2026 independent auditor’s report was issued by Harrowgate Audit LLP, Sheffield (dated 11 March 2027) [3][6][23][29].
- The board minutes, Q3 business review, FY2026 financial statements, supplier agreements, procurement policy, and product specifications contain no mention of an external auditor change [7][8][9][10][11][12][13][14][15][16][17][18][19][20][21][24][25][30].
```

**Citations:**
- `[1]` `Internal_Audit_Report_2026.pdf` p.2–3 (section: `None`, verified: `verified`): "2.1 The scope covered: supplier onboarding and due diligence; competitive tendering and single-source approvals; contract terms and liability caps; purchase order discipline; invoice matching and payment; duplicate payme"
- `[2]` `FY2025_Annual_Report.pdf` p.9–11 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The external procurement review identified gaps in contract record-keeping and in the consistency of approval evidence for single-source awards.\nA remediation programme is underway and is expected to complete by the thir"
- `[3]` `FY2026_Annual_Report.pdf` p.11–14 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nDividends\nAn interim dividend of 3.10p per ordinary share was paid on 30 September 2026 (\u00a31,240,000).\nThe directors"
- `[4]` `Internal_Audit_Report_2026.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nInternal Audit Report Procurement and supplier payments \u00b7 Period 1 January to 30 September 2026\n| Reference | Internal Audit Report \u2014 Procurement and Supplier Payments |\n| --- | --- |\n| Repo"
- `[5]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[6]` `FY2026_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.\nThis is the fourth consecutive year of dividend growth.\nThe board has also approved a \u00a34.2m investment in a th"
- `[7]` `Supplier_Agreement_Original_2023.pdf` p.7–8 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Schedule 6 \u2014 Change control\n1  No change to a Specification, a Product, a manufacturing process or a subcontractor may be implemented without a written change request accepted by the Customer.\n2  A change request shall s"
- `[8]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[9]` `Procurement_and_Compliance_Policy.pdf` p.6–6 (section: `None`, verified: `verified`): "15. Review 15.1 This policy is reviewed at least every 24 months, or earlier if there is a material change in law, organisational structure or risk appetite. 15.2 Proposed changes must be consulted on with the Audit Comm"
- `[10]` `Product_Technical_Specifications.pdf` p.1–1 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nTechnical Specification KV-440 / KV-440X \u00b7 Document TS-440 \u00b7 Rev C \u00b7 12 September 2026\nReference KV-440 and KV-440X Valve Series \u2014 Technical Specification\nApplies to KV-440 and KV-440X valve"
- `[11]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 16 July 2026`, verified: `verified`): "1. Minutes of 18 June 2026 were approved. The Chief Financial Officer confirmed that the variation deed with Tarnwell Polymers Ltd had been executed on 18 June 2026 and that the revised terms applied from 1 July 2026, wi"
- `[12]` `Q3_2026_Business_Review.pptx` p.1–1 (section: `Slide 1`, verified: `verified`): "## Slide 1\nQ3 2026 Business Review\nKestrelvale Manufacturing Ltd \u00b7 22 October 2026 \u00b7 Board and senior leadership"
- `[13]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[14]` `Supplier_Agreement_Original_2023.pdf` p.6–7 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "The quality target is not more than 250 defective parts per million.\n3  The Supplier shall submit a corrective action plan within ten Business Days of a written request following any month in which either target is misse"
- `[15]` `Supplier_Agreement_Revised_2026.docx` p.6–6 (section: `Annex 3 — Transition obligations`, verified: `verified`): "4. Any tooling returned shall be cleaned, preserved and packed for transport in accordance with the Supplier's standard preservation procedure."
- `[16]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[17]` `Product_Technical_Specifications.pdf` p.5–6 (section: `None`, verified: `verified`): "15.1 Manual operation is by a 120 mm handwheel with an anti-clockwise opening direction.\nThe stem accepts a 14 mm square drive for a portable actuator.\n15.2 The AC-40 pneumatic actuator is available for both models and i"
- `[18]` `Board_Meeting_Minutes_2026.docx` p.5–5 (section: `Meeting held 3 December 2026`, verified: `verified`): "7. Subsidiary matters. The board noted the dormant status of Kestrelvale Coatings Ltd and approved the filing of dormant accounts. The board also noted that the 2027 insurance programme would be placed in January 2027 an"
- `[19]` `Q3_2026_Business_Review.pptx` p.10–10 (section: `Slide 10`, verified: `verified`): "## Slide 10\nCapital and liquidity\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 \u00a340.0m revolving facility maturing 31 March 2029; \u00a316.0m undrawn\n\u2022 Covenant headroom 1.4x at 30 September\n\u2022 Capex 9M \u00a36.4m, full"
- `[20]` `Financial_Statements_FY2026.xlsx` p.1–2 (section: `Sheet: Balance Sheet`, verified: `verified`): "## Sheet: Balance Sheet\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated balance sheet |  |  |  |  |  |\n| As at 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Line item | "
- `[21]` `Q3_2026_Business_Review.pptx` p.4–4 (section: `Slide 4`, verified: `verified`): "## Slide 4\nSegment performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Fluid Handling: \u00a355.6m, +4.9%, margin held by surcharge recovery\n\u2022 Precision Seals: \u00a330.4m, +2.8%, KV-440X launch costs absorbed\n\u2022 "
- `[22]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[23]` `FY2026_Annual_Report.pdf` p.9–9 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Stainless steel prices rose 9% during 2026.\nSurcharge recovery lagged by one quarter in Industrial Coatings.\nA 10% movement in stainless steel prices would affect cost of sales by approximately \u00a32.8m."
- `[24]` `Supplier_Agreement_Revised_2026.docx` p.2–3 (section: `7. Delivery, payment and indexation`, verified: `verified`): "## 7. Delivery, payment and indexation\n7.1 Clause 6.2 shall be deleted and replaced with: \u201cProducts shall be delivered DDP Kestrelvale Leeds (Incoterms 2020) to the Customer's distribution centre at Leeds.\u201d\n7.2 Clause 5."
- `[25]` `Product_Technical_Specifications.pdf` p.6–7 (section: `None`, verified: `verified`): "Symptom Likely cause Action\nLeakage at the seat in the first month Debris trapped during installation Flush, strip and inspect the seat\nKV-440 and KV-440X Valve Series \u2014 Technical Specification Kestrelvale Manufacturing "
- `[26]` `FY2025_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 12 March 2026\nThis document contains forward-looking statements.\nActual outcomes may differ material"
- `[27]` `Internal_Audit_Report_2026.pdf` p.4–5 (section: `None`, verified: `verified`): "The revised cap of \u00a3750,000 is compliant.\nA review of the remaining critical-component contracts will be completed by 31 March 2027.\nOwner: Tomasz Wieczorek.\nDue: 31 March 2027.\nInternal Audit Report \u2014 Procurement and Su"
- `[28]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[29]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[30]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `KESTRELVALE MANUFACTURING LTD`, verified: `verified`): "## KESTRELVALE MANUFACTURING LTD\nMinutes of the board of directors\nExtracts for the year ended 31 December 2026, circulated to the board on 8 January 2027.\nThese extracts are not verbatim; they record the resolutions pas"

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30]`, comps=`['c1']`): The supplied documents do not show that Kestrelvale changed its external auditor during 2026 [1][2][3][4][5][6][7][8][9][10][11][12][13][14][15][16][17][18][19][20][21][22][23][24][25][26][27][28][29][30]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[26, 2, 5, 22]`, comps=`['c1']`): - FY2025 identifies Harrowgate Audit LLP, Sheffield, as the auditor [26], and states the Audit Committee is responsible for the relationship with the external auditor [2][5][22]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1, 4, 27]`, comps=`['c1']`): - The 2026 internal audit report states it did not rely on the external auditor’s work and is not a substitute for the external auditor’s opinion, but it does not mention any auditor change [1][4][27]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[28, 3, 6, 23, 29]`, comps=`['c1']`): - FY2026 states the Audit Committee reviewed the external auditor’s independence and recommended reappointment [28], and the FY2026 independent auditor’s report was issued by Harrowgate Audit LLP, Sheffield (dated 11 March 2027) [3][6][23][29]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 24, 25, 30]`, comps=`['c1']`): - The board minutes, Q3 business review, FY2026 financial statements, supplier agreements, procurement policy, and product specifications contain no mention of an external auditor change [7][8][9][10][11][12][13][14][15][16][17][18][19][20][21][24][25][30]. — _reason: verification timed out after 20s_

### Q32 (misleading_premise · medium)

- **Status:** `supported` | **Fully Grounded:** `True` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `55641.31` (server `55626`) | ret `2848.09` | gen `37499.72` | ver `15234.0`
- **Tokens & Cost:** gen `8679/252` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `3746/100` (`$0.0` `known_free_tier`) | ledger delta `12777`

**Submitted Prompt:**
```text
What was the financial impact of the fire at the Leeds distribution centre in July 2026?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not reported in sources

The supplied documents do not report a fire at the Leeds distribution centre in July 2026, and they provide no financial impact for such an event [1][2][3][4][5][6][7][8][9][10][11][12][13][14][15][16][17][18][19][20][21][22][23][24][25][26][27][28][29][30].

- Closest reported incidents: a January 2026 storm interruption at the Sheffield plant cost £0.4m, of which £0.31m was recovered from insurers in November 2026 (not a Leeds fire) [1][23]; a 2024 seal failure claim was settled in July 2026 for £0.35m (not a fire or distribution-centre incident) [25].
- Leeds distribution centre references in the sources cover operations and delivery terms only (45,600 order lines, 98.6% stock accuracy, 88% of designed pick capacity in December 2026; DAP Leeds changed to DDP Kestrelvale Leeds), with no fire mentioned [1][3][4][7][23].
```

**Citations:**
- `[1]` `FY2026_Annual_Report.pdf` p.4–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.\nDaniel Okafor\nChief E"
- `[2]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 16 July 2026`, verified: `verified`): "## Meeting held 16 July 2026\nPresent: M.\nEllery (Chair), D.\nOkafor, R.\nThorne, P.\nRaghunathan, G.\nLansdowne.\nIn attendance: H.\nMarsh, J.\nPeel (Group Financial Controller, item 2)."
- `[3]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[4]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "6. Delivery, risk and title 6.1  Time of delivery is of the essence for all Products. 6.2  Products shall be delivered DAP Leeds (Incoterms 2020) to the Customer's distribution centre at Leeds, or to such other address a"
- `[5]` `FY2025_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 12 March 2026\nThis document contains forward-looking statements.\nActual outcomes may differ material"
- `[6]` `Internal_Audit_Report_2026.pdf` p.4–4 (section: `None`, verified: `verified`): "Criteria.\nClause 8.2 of PRO-PR-004 requires a purchase order to be raised before the supplier's invoice is received, and prohibits payment where there is no matching purchase order.\nCause.\nTwo of the three orders related"
- `[7]` `Supplier_Agreement_Revised_2026.docx` p.2–3 (section: `7. Delivery, payment and indexation`, verified: `verified`): "## 7. Delivery, payment and indexation\n7.1 Clause 6.2 shall be deleted and replaced with: \u201cProducts shall be delivered DDP Kestrelvale Leeds (Incoterms 2020) to the Customer's distribution centre at Leeds.\u201d\n7.2 Clause 5."
- `[8]` `Procurement_and_Compliance_Policy.pdf` p.5–5 (section: `None`, verified: `verified`): "10. Payment and financial control"
- `[9]` `Product_Technical_Specifications.pdf` p.4–4 (section: `None`, verified: `verified`): "11.1 The KV-440 series is not suitable for chlorine service, for oxygen service, or for hydrofluoric acid.\nThe KV-900 series must be used for these media.\n11.2 The valves are not fire-rated and must not be used where a f"
- `[10]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[11]` `Financial_Statements_FY2026.xlsx` p.1–1 (section: `Sheet: Index`, verified: `verified`): "## Sheet: Index\n| Kestrelvale Manufacturing Ltd |  |\n| --- | --- |\n| Consolidated financial statements \u2014 working file |  |\n| Year ended 31 December 2026 |  |\n| Prepared by | Jonathan Peel, Group Financial Controller |\n| "
- `[12]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[13]` `Supplier_Agreement_Original_2023.pdf` p.7–8 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Schedule 6 \u2014 Change control\n1  No change to a Specification, a Product, a manufacturing process or a subcontractor may be implemented without a written change request accepted by the Customer.\n2  A change request shall s"
- `[14]` `Supplier_Agreement_Revised_2026.docx` p.5–5 (section: `Annex 2 — Illustration of the price adjustment`, verified: `verified`): "## Annex 2 \u2014 Illustration of the price adjustment\nThe following table illustrates the effect of clause 3.1 on the principal Products.\nFigures are per unit in pounds sterling and are provided for illustration only; the Ch"
- `[15]` `Procurement_and_Compliance_Policy.pdf` p.4–4 (section: `None`, verified: `verified`): "7. Exceptions 7.1 A departure from this policy is permitted only under a documented exception. Exceptions are not retrospective: an exception must be approved before the commitment is made. 7.2 Exception requests must be"
- `[16]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "| PO number | Supplier | Value (\u00a3) | PO date | Invoice date | Exception |\n| --- | --- | --- | --- | --- | --- |\n| PO-2026-0408 | Tarnwell Polymers Ltd | 184,200 | 12 May 2026 | 18 May 2026 | None |\n| PO-2026-0412 | Tarnw"
- `[17]` `Product_Technical_Specifications.pdf` p.6–6 (section: `None`, verified: `verified`): "17.1 Each shipment is accompanied by a declaration of conformity referencing PED 2014/68/EU, the applicable category and the notified body number where required.\n17.2 The KV-440 series holds a WRAS approval for potable w"
- `[18]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 16 July 2026`, verified: `verified`): "1. Minutes of 18 June 2026 were approved. The Chief Financial Officer confirmed that the variation deed with Tarnwell Polymers Ltd had been executed on 18 June 2026 and that the revised terms applied from 1 July 2026, wi"
- `[19]` `Q3_2026_Business_Review.pptx` p.4–4 (section: `Slide 4`, verified: `verified`): "## Slide 4\nSegment performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Fluid Handling: \u00a355.6m, +4.9%, margin held by surcharge recovery\n\u2022 Precision Seals: \u00a330.4m, +2.8%, KV-440X launch costs absorbed\n\u2022 "
- `[20]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[21]` `Internal_Audit_Report_2026.pdf` p.7–8 (section: `None`, verified: `verified`): "| Severity | Definition |\n| --- | --- |\n| High | Control failure with actual or likely material financial, regulatory or safety impact; Audit Committee attention required |\n| Medium | Control failure with limited financi"
- `[22]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "extension of the term from 28 February 2028 to 28 February 2031;\na price reduction of 4.5% effective from 1 July 2026;\nreplacement of the flat 0.5% rebate with tiered rebates of 1.0% to 2.0% above \u00a315.0m;\nan increase in "
- `[23]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[24]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 10 September 2026`, verified: `verified`): "2. Rebate accrual. The Chief Financial Officer confirmed that the Tarnwell rebate had not been accrued in the management accounts for the nine months to 30 September 2026 and that a monthly accrual would be introduced. T"
- `[25]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The 2024 seal failure claim was settled in July 2026 for \u00a30.35m, which was within the provision carried at 31 December 2025.\nNo other material claims are outstanding."
- `[26]` `Internal_Audit_Report_2026.pdf` p.9–9 (section: `None`, verified: `verified`): "The exception register contained four live entries at 30 September 2026.\nThe extract below records the entries relevant to this review.\nEach entry records the clause departed from, the approver and the expiry date.\n| Ref"
- `[27]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `1. Definitions and interpretation`, verified: `verified`): "## 1. Definitions and interpretation\n1.1 In this Deed, unless the context otherwise requires, words and expressions defined in the Original Agreement have the same meanings when used in this Deed.\n1.2 \u201cEffective Date\u201d me"
- `[28]` `Board_Meeting_Minutes_2026.docx` p.5–5 (section: `Meeting held 3 December 2026`, verified: `verified`): "6. Cyber and data. The Chief Financial Officer reported that the penetration test commissioned in July had identified two medium-severity issues in the new ERP environment, both remediated. No data loss had occurred."
- `[29]` `FY2025_Annual_Report.pdf` p.6–7 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Rest of world 15,480 15,000 +3.2%\nTotal revenue 148,610 139,820 +6.3%\nNo single customer represented more than 10% of revenue in either year.\nThe ten largest customers accounted for 34% of revenue (2024: 36%).\nCash flow "
- `[30]` `Internal_Audit_Report_2026.pdf` p.7–7 (section: `None`, verified: `verified`): "| Ref | Owner | Due date | Accepted |\n| --- | --- | --- | --- |\n| F-01 | Head of Procurement | 30 April 2027 | Yes |\n| F-02 | Group Financial Controller | 31 December 2026 | Yes |\n| F-03 | Group Financial Controller | 31"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30]`, comps=`['c1']`): The supplied documents do not report a fire at the Leeds distribution centre in July 2026, and they provide no financial impact for such an event [1][2][3][4][5][6][7][8][9][10][11][12][13][14][15][16][17][18][19][20][21][22][23][24][25][26][27][28][29][30]. — _reason: Evidence contains no Leeds fire in July 2026 or related financial impact._
- `supported` (verifier=`entailment`, markers=`[1, 23, 25]`, comps=`['c1']`): - Closest reported incidents: a January 2026 storm interruption at the Sheffield plant cost £0.4m, of which £0.31m was recovered from insurers in November 2026 (not a Leeds fire) [1][23]; a 2024 seal failure claim was settled in July 2026 for £0.35m (not a fire or distribution-centre incident) [25]. — _reason: Both incidents and figures match cited evidence; neither is a Leeds fire._
- `supported` (verifier=`entailment`, markers=`[1, 3, 4, 7, 23]`, comps=`['c1']`): - Leeds distribution centre references in the sources cover operations and delivery terms only (45,600 order lines, 98.6% stock accuracy, 88% of designed pick capacity in December 2026; DAP Leeds changed to DDP Kestrelvale Leeds), with no fire mentioned [1][3][4][7][23]. — _reason: Leeds references show operations/delivery terms only; no fire mentioned._

### Q33 (misleading_premise · medium)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `127884.82` (server `127871`) | ret `4603.56` | gen `83520.94` | ver `39714.0`
- **Tokens & Cost:** gen `4455/678` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `4215/33` (`$0.0` `known_free_tier`) | ledger delta `9381`

**Submitted Prompt:**
```text
Since the 2026 variation removed the volume rebate scheme, what replaced it?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Tiered rebate replaced volume rebate

**Component 1 (volume rebate removed):** The original 2023 agreement included a “Volume rebate” clause (Clause 8) [3]. The Q3 2026 business review reports a Tarnwell variation deed executed 18 June 2026 (effective 1 July 2026) with revised rebate terms [5]. The internal audit report states that, under the revised agreement, the rebate for the Contract Year ending 28 February 2027 is 1.0% of annual invoiced value above £15.0m [9]. Board minutes (18 June 2026) state the tender threshold was £150,000 and that compliance would be assessed at the next variation, but they do not state that the volume rebate scheme was removed [7]. The FY2025 annual report does not mention the rebate scheme [1].

**Component 2 (what replaced it):** The sources assigned to this component do not state what replaced the volume rebate scheme [2][4][6][8][10]. The revised agreement excerpt shows delivery, payment, and CPI indexation changes only (DDP Leeds, 45-day payment, CPI adjustment capped at 3%) [2]. The FY2025 annual report excerpt reports cash flow, funding, and segment figures with no rebate terms [4]. The procurement policy sets general procurement standards but does not describe a rebate replacement [6]. The product technical specification covers KV-440/KV-440X requirements only [8]. The internal audit report page provided contains only an “IT general controls and reporting” heading with no rebate detail [10].

**Replacement (other sources):** The revised 2026 agreement deleted original Clause 8.2 and Schedule 4 and replaced them with revised rebate provisions in Schedule A, applying from the Contract Year commencing 1 March 2026 (no rebate for the year ended 28 February 2026 other than under the original agreement) [15]. The sources conflict on the replacement terms: the Q3 2026 business review states a tiered rebate of 1.0% to 2.0% above £15.0m of annual spend [5], while the internal audit report states a 1.0% rebate above £15.0m (expected £179,400; nine-month overstatement £134,550) [9], and the FY2026 auditor’s report states tiered rebates of 1.0% to 2.0% above £15.0m with £179,400 recognised [13]. The sources do not resolve this rate/tier conflict [5][9][13]. The board minutes report a £150,000 tender threshold, while the internal audit report reports £17.94m annualised invoiced value; these are different measures in different contexts [7][9].

**Other documents:** Board minutes (14 May 2026) ratified exception EX-2026-03 and noted a variation deed was expected in June, but do not describe the rebate replacement [11]. The procurement policy purpose section does not describe the rebate scheme [12]. The FY2026 annual report tax-rate note does not address the rebate scheme [14]. The original agreement delivery/risk/title clause does not state the rebate replacement [16].
```

**Citations:**
- `[1]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[2]` `Supplier_Agreement_Revised_2026.docx` p.2–3 (section: `7. Delivery, payment and indexation`, verified: `verified`): "## 7. Delivery, payment and indexation\n7.1 Clause 6.2 shall be deleted and replaced with: \u201cProducts shall be delivered DDP Kestrelvale Leeds (Incoterms 2020) to the Customer's distribution centre at Leeds.\u201d\n7.2 Clause 5."
- `[3]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "8. Volume rebate Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267 Page 3 of 8"
- `[4]` `FY2025_Annual_Report.pdf` p.6–7 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Rest of world 15,480 15,000 +3.2%\nTotal revenue 148,610 139,820 +6.3%\nNo single customer represented more than 10% of revenue in either year.\nThe ten largest customers accounted for 34% of revenue (2024: 36%).\nCash flow "
- `[5]` `Q3_2026_Business_Review.pptx` p.5–5 (section: `Slide 5`, verified: `verified`): "## Slide 5\nProcurement \u2014 Tarnwell variation\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Variation deed executed 18 June 2026, effective 1 July 2026\n\u2022 Price reduction of 4.5% applied to schedule prices\n\u2022 Ann"
- `[6]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[7]` `Board_Meeting_Minutes_2026.docx` p.2–2 (section: `Meeting held 18 June 2026`, verified: `verified`): "3. Procurement policy. The Head of Procurement confirmed that the revised policy (version 4.2) had been in force since 1 January 2026 and that the tender threshold was now \u00a3150,000. The board noted that the 2023 agreemen"
- `[8]` `Product_Technical_Specifications.pdf` p.2–2 (section: `None`, verified: `verified`): "1.1 This specification defines the design, materials, performance, testing and marking requirements for the KV-440 and KV-440X valve series.\nIt applies to valve bodies supplied as castings or as fully assembled valves wi"
- `[9]` `Internal_Audit_Report_2026.pdf` p.3–4 (section: `None`, verified: `verified`): "Owner: Tomasz Wieczorek.\nDue: 30 April 2027.\nF-02 \u2014 FY2026 rebate not accrued (Medium) Condition.\nUnder the revised agreement the rebate for the Contract Year ending 28 February 2027 is 1.0 per cent of annual invoiced va"
- `[10]` `Internal_Audit_Report_2026.pdf` p.6–6 (section: `None`, verified: `verified`): "5. IT general controls and reporting"
- `[11]` `Board_Meeting_Minutes_2026.docx` p.1–1 (section: `Meeting held 14 May 2026`, verified: `verified`): "1. Audit Committee report. P. Raghunathan reported that the Audit Committee had met on 7 May 2026 and had RATIFIED exception EX-2026-03 approved by the board on 12 February 2026, noting that the arrangement was temporary"
- `[12]` `Procurement_and_Compliance_Policy.pdf` p.2–2 (section: `None`, verified: `verified`): "1.1 This policy sets out the minimum standards that apply to the purchase of goods and services by Kestrelvale Manufacturing Ltd and its subsidiaries.\nIt exists to ensure that the group obtains value for money, manages s"
- `[13]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[14]` `FY2026_Annual_Report.pdf` p.18–18 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The effective tax rate was 25.0% (2025: 26.8%).\nThe reduction reflects the full-year effect of the increased capital allowances claim on the machining investment and a \u00a30.2m deferred tax credit on the ERP intangible."
- `[15]` `Supplier_Agreement_Revised_2026.docx` p.2–2 (section: `4. Rebate`, verified: `verified`): "## 4. Rebate\n4.1 Clause 8.2 of the Original Agreement and Schedule 4 are deleted and replaced with the provisions set out in Schedule A to this Deed.\n4.2 The revised rebate applies to the Contract Year commencing 1 March"
- `[16]` `Supplier_Agreement_Original_2023.pdf` p.3–3 (section: `None`, verified: `verified`): "6. Delivery, risk and title 6.1  Time of delivery is of the essence for all Products. 6.2  Products shall be delivered DAP Leeds (Incoterms 2020) to the Customer's distribution centre at Leeds, or to such other address a"

**Claim Verification:**
- `unsupported` (verifier=`lexical`, markers=`[3]`, comps=`['c1']`): **Component 1 (volume rebate removed):** The original 2023 agreement included a “Volume rebate” clause (Clause 8) [3]. — _reason: _
- `error` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): The Q3 2026 business review reports a Tarnwell variation deed executed 18 June 2026 (effective 1 July 2026) with revised rebate terms [5]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[9]`, comps=`['c1']`): The internal audit report states that, under the revised agreement, the rebate for the Contract Year ending 28 February 2027 is 1.0% of annual invoiced value above £15.0m [9]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[7]`, comps=`['c1']`): Board minutes (18 June 2026) state the tender threshold was £150,000 and that compliance would be assessed at the next variation, but they do not state that the volume rebate scheme was removed [7]. — _reason: _
- `error` (verifier=`entailment`, markers=`[1]`, comps=`['c1']`): The FY2025 annual report does not mention the rebate scheme [1]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[2, 4, 6, 8, 10]`, comps=`['c2']`): **Component 2 (what replaced it):** The sources assigned to this component do not state what replaced the volume rebate scheme [2][4][6][8][10]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[2]`, comps=`['c2']`): The revised agreement excerpt shows delivery, payment, and CPI indexation changes only (DDP Leeds, 45-day payment, CPI adjustment capped at 3%) [2]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[4]`, comps=`['c2']`): The FY2025 annual report excerpt reports cash flow, funding, and segment figures with no rebate terms [4]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[6]`, comps=`['c2']`): The procurement policy sets general procurement standards but does not describe a rebate replacement [6]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[8]`, comps=`['c2']`): The product technical specification covers KV-440/KV-440X requirements only [8]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[10]`, comps=`['c2']`): The internal audit report page provided contains only an “IT general controls and reporting” heading with no rebate detail [10]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[15]`, comps=`['c1', 'c2']`): **Replacement (other sources):** The revised 2026 agreement deleted original Clause 8.2 and Schedule 4 and replaced them with revised rebate provisions in Schedule A, applying from the Contract Year commencing 1 March 2026 (no rebate for the year ended 28 February 2026 other than under the original agreement) [15]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[5, 9, 13]`, comps=`['c1']`): The sources conflict on the replacement terms: the Q3 2026 business review states a tiered rebate of 1.0% to 2.0% above £15.0m of annual spend [5], while the internal audit report states a 1.0% rebate above £15.0m (expected £179,400; nine-month overstatement £134,550) [9], and the FY2026 auditor’s report states tiered rebates of 1.0% to 2.0% above £15.0m with £179,400 recognised [13]. — _reason: _
- `error` (verifier=`entailment`, markers=`[5, 9, 13]`, comps=`['c1']`): The sources do not resolve this rate/tier conflict [5][9][13]. — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[7, 9]`, comps=`['c1']`): The board minutes report a £150,000 tender threshold, while the internal audit report reports £17.94m annualised invoiced value; these are different measures in different contexts [7][9]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[11]`, comps=`['c1']`): **Other documents:** Board minutes (14 May 2026) ratified exception EX-2026-03 and noted a variation deed was expected in June, but do not describe the rebate replacement [11]. — _reason: _
- `error` (verifier=`entailment`, markers=`[12]`, comps=`['c1']`): The procurement policy purpose section does not describe the rebate scheme [12]. — _reason: verification timed out after 20s_
- `unsupported` (verifier=`lexical`, markers=`[14]`, comps=`['c1']`): The FY2026 annual report tax-rate note does not address the rebate scheme [14]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[16]`, comps=`['c2']`): The original agreement delivery/risk/title clause does not state the rebate replacement [16]. — _reason: Clause 6 contains no rebate or replacement terms._

### Q34 (misleading_premise · easy)

- **Status:** `verification_failed` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `68578.01` (server `68565`) | ret `2665.7` | gen `45807.82` | ver `20010.0`
- **Tokens & Cost:** gen `10182/444` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `5093/0` (`$0.0` `known_free_tier`) | ledger delta `15719`

**Submitted Prompt:**
```text
Why did Kestrelvale discontinue the KV-440 valve in 2026 after launching the KV-440X?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: Not discontinued

The sources do not show that Kestrelvale discontinued the KV-440 valve in 2026; they indicate the opposite. [27] The KV-440/KV-440X technical specification states that revision C does not obsolete the KV-440, that both models remain in the catalogue, and that the KV-440 is intended for legacy systems, spares, and replacement while the KV-440X is intended for new installations above 25 bar. [27][2] The 2026 operating review states that the KV-440X entered series production in September 2026 and that the KV-440 baseline remains in production for legacy spares and for customers whose systems are approved only against the lower pressure rating. [5] The 2026 annual report appendix reports 2026 revenue for KV-440 valve bodies (25, 32, 40, and 50 mm) as well as KV-440X 40 mm revenue. [3] The 2026 auditor’s report notes £2.1m of inventory relating to the KV-440 baseline being superseded for new installations, not that the product was discontinued. [4]

Other provided documents are consistent with continued KV-440 availability or do not contain evidence of a 2026 discontinuation: the 2025 annual report discusses the KV-440X development/release plan but not KV-440 discontinuation [1][14]; the technical specification details both models’ materials, performance, dimensions, accessories, ordering, and spare kits [6][22][23][24][26][28]; the Q3 2026 business review notes KV-440X launch costs but no discontinuation [12][20]; the FY2026 financial statements show KV-440-related supplier spend/inventory context without a discontinuation statement [13][21][29]; the 2023 and 2026 Tarnwell agreements include KV-440 valve body castings [7][8][15][16]; and the procurement policy, internal audit report, and board minutes contain no KV-440 discontinuation decision [9][10][11][17][18][19][25][30].
```

**Citations:**
- `[1]` `FY2025_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Two themes dominated the year.\nFirst, the group continued to shift its revenue mix towards higher-margin aftermarket and service activity, which now represents 16.8% of revenue.\nSecond, inflation in polymer and stainless"
- `[2]` `Product_Technical_Specifications.pdf` p.1–1 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nTechnical Specification KV-440 / KV-440X \u00b7 Document TS-440 \u00b7 Rev C \u00b7 12 September 2026\nReference KV-440 and KV-440X Valve Series \u2014 Technical Specification\nApplies to KV-440 and KV-440X valve"
- `[3]` `FY2026_Annual_Report.pdf` p.19–20 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The company has 40,000,000 ordinary shares of \u00a30.10 each in issue at 31 December 2026 (2025: 40,000,000).\nNo shares were issued, bought back or cancelled during the year.\nAppendix: revenue and gross profit by product fam"
- `[4]` `FY2026_Annual_Report.pdf` p.13–15 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 13 of 20\nIndependent auditor's report to the members of Kestrelvale Manufacturing Ltd\nOpinion\nWe have audited the financial statements of Kest"
- `[5]` `FY2026_Annual_Report.pdf` p.4–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The agreement also changes termination for convenience from 90 days to 180 days, with an early termination fee, and moves delivery terms from DAP Leeds to DDP Kestrelvale Leeds under Incoterms 2020.\nDaniel Okafor\nChief E"
- `[6]` `Product_Technical_Specifications.pdf` p.6–6 (section: `None`, verified: `verified`): "16.1 The ordering code is constructed as model, nominal bore, connection type, seal option and accessory suffix.\nFor example, KV-440X-40-BSP-FFKM-PA denotes a 40 mm KV-440X with BSPP ports, FFKM seals and a pneumatic act"
- `[7]` `Supplier_Agreement_Original_2023.pdf` p.6–6 (section: `section 54 of the Modern Slavery Act 2015, and shall confirm its status in writing on request.`, verified: `verified`): "Framework Supply Agreement \u2014 Tarnwell Polymers Ltd Kestrelvale Manufacturing Ltd \u00b7 08841267\nSchedule 1 \u2014 Products\n| Product code | Description | Material | Nominal bore |\n| --- | --- | --- | --- |\n| TAR-SEAL-220-25 | PS-"
- `[8]` `Supplier_Agreement_Revised_2026.docx` p.6–6 (section: `Execution`, verified: `verified`): "## Execution\nExecuted as a deed on 18 June 2026.\nSigned for and on behalf of KESTRELVALE MANUFACTURING LTD\nName: Rebecca Thorne\nPosition: Chief Financial Officer\nSigned for and on behalf of TARNWELL POLYMERS LTD\nName: Ia"
- `[9]` `Procurement_and_Compliance_Policy.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nProcurement and Compliance Policy PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026\n| Reference | Procurement and Compliance Policy |\n| --- | --- |\n| Owner | Tomasz Wieczorek, Head of Proc"
- `[10]` `Internal_Audit_Report_2026.pdf` p.8–8 (section: `None`, verified: `verified`): "| PO number | Supplier | Value (\u00a3) | PO date | Invoice date | Exception |\n| --- | --- | --- | --- | --- | --- |\n| PO-2026-0408 | Tarnwell Polymers Ltd | 184,200 | 12 May 2026 | 18 May 2026 | None |\n| PO-2026-0412 | Tarnw"
- `[11]` `Board_Meeting_Minutes_2026.docx` p.4–4 (section: `Meeting held 3 December 2026`, verified: `verified`): "4. Dividends. The board indicated its intention to recommend a final dividend of 4.10p per ordinary share for 2026, subject to the year-end results."
- `[12]` `Q3_2026_Business_Review.pptx` p.4–4 (section: `Slide 4`, verified: `verified`): "## Slide 4\nSegment performance\nKestrelvale Manufacturing Ltd \u00b7 Q3 2026 Business Review\n\u2022 Fluid Handling: \u00a355.6m, +4.9%, margin held by surcharge recovery\n\u2022 Precision Seals: \u00a330.4m, +2.8%, KV-440X launch costs absorbed\n\u2022 "
- `[13]` `Financial_Statements_FY2026.xlsx` p.3–3 (section: `Sheet: Supplier Spend`, verified: `verified`): "## Sheet: Supplier Spend\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Supplier spend analysis |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Supplier "
- `[14]` `FY2025_Annual_Report.pdf` p.4–5 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "We have since introduced daily capacity reviews and a formal supplier delivery scorecard, and we expect on-time delivery to recover through 2026.\nInventory also grew faster than revenue.\nClosing inventory of \u00a317.3m repre"
- `[15]` `Supplier_Agreement_Original_2023.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nFramework Supply Agreement Dated 1 March 2023\n| Reference | Framework Supply Agreement \u2014 Tarnwell Polymers Ltd |\n| --- | --- |\n| Supplier | Tarnwell Polymers Ltd |\n| Supplier number | SUP-00"
- `[16]` `Supplier_Agreement_Revised_2026.docx` p.1–1 (section: `VARIATION DEED`, verified: `verified`): "## VARIATION DEED\nrelating to a Framework Supply Agreement dated 1 March 2023\nbetween KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD\nDated 18 June 2026"
- `[17]` `Procurement_and_Compliance_Policy.pdf` p.3–3 (section: `None`, verified: `verified`): "6. Contract terms Procurement and Compliance Policy Kestrelvale Manufacturing Ltd \u00b7 08841267 Page 3 of 8"
- `[18]` `Internal_Audit_Report_2026.pdf` p.1–2 (section: `None`, verified: `verified`): "KESTRELVALE MANUFACTURING LTD\nInternal Audit Report Procurement and supplier payments \u00b7 Period 1 January to 30 September 2026\n| Reference | Internal Audit Report \u2014 Procurement and Supplier Payments |\n| --- | --- |\n| Repo"
- `[19]` `Board_Meeting_Minutes_2026.docx` p.4–4 (section: `Meeting held 3 December 2026`, verified: `verified`): "## Meeting held 3 December 2026\nPresent: M.\nEllery (Chair), D.\nOkafor, R.\nThorne, P.\nRaghunathan, G.\nLansdowne.\nIn attendance: H.\nMarsh, T.\nWieczorek (item 2)."
- `[20]` `Q3_2026_Business_Review.pptx` p.1–1 (section: `Slide 1`, verified: `verified`): "## Slide 1\nQ3 2026 Business Review\nKestrelvale Manufacturing Ltd \u00b7 22 October 2026 \u00b7 Board and senior leadership"
- `[21]` `Financial_Statements_FY2026.xlsx` p.1–2 (section: `Sheet: Balance Sheet`, verified: `verified`): "## Sheet: Balance Sheet\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated balance sheet |  |  |  |  |  |\n| As at 31 December 2026 \u00b7 \u00a3000 |  |  |  |  |  |\n| Line item | "
- `[22]` `Product_Technical_Specifications.pdf` p.2–3 (section: `None`, verified: `verified`): "Component KV-440 KV-440X\nBody and bonnet AISI 316L (1.4404) AISI 316L (1.4404), solution annealed\nStem AISI 316 (1.4401) AISI 316 (1.4401), rolled thread\nSeal FKM FFKM\nSeat PTFE PEEK\nBody casting standard EN 10213 EN 102"
- `[23]` `Product_Technical_Specifications.pdf` p.5–6 (section: `None`, verified: `verified`): "15.1 Manual operation is by a 120 mm handwheel with an anti-clockwise opening direction.\nThe stem accepts a 14 mm square drive for a portable actuator.\n15.2 The AC-40 pneumatic actuator is available for both models and i"
- `[24]` `Product_Technical_Specifications.pdf` p.5–5 (section: `None`, verified: `verified`): "Principal dimensions (mm)\nModel Face to face Body OD Height Port thread Weight\nKV-440-25 110 58 96 G 1\" 1.42 kg\nKV-440-32 130 66 108 G 1\u00bc\" 1.86 kg\nKV-440-40 150 74 118 G 1\u00bd\" 2.61 kg\nKV-440-50 190 92 132 DN50 flanged 4.12"
- `[25]` `Procurement_and_Compliance_Policy.pdf` p.7–7 (section: `None`, verified: `verified`): "Procurement and Compliance Policy Kestrelvale Manufacturing Ltd \u00b7 08841267\nAppendix A \u2014 Critical components\nThe following categories are designated critical components for the purposes of clause 6.4.\nThe list is maintain"
- `[26]` `Product_Technical_Specifications.pdf` p.3–4 (section: `None`, verified: `verified`): "7.1 The table below states the flow coefficient (Cv) at the nominal bore.\nValues are measured at 20 \u00b0C with water and are stated for the fully open position.\nFlow coefficient by nominal bore\nNominal bore KV-440 Cv KV-440"
- `[27]` `Product_Technical_Specifications.pdf` p.7–7 (section: `None`, verified: `verified`): "Revision Date Change ECN\nA 14 May 2019 Initial release, KV-440 only ECN-0441\nB 4 March 2024 Added 50 mm flanged model; revised seat material ECN-0912\nC 12 September 2026 Added KV-440X; revised derating table; new section"
- `[28]` `Product_Technical_Specifications.pdf` p.7–8 (section: `None`, verified: `verified`): "Appendix B \u2014 Declaration of conformity (extract)\nThe declaration supplied with each valve states: the manufacturer (Kestrelvale Manufacturing Ltd, Sheffield); the product description and model; the directive applied (201"
- `[29]` `FY2026_Annual_Report.pdf` p.5–6 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2026 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 5 of 20\nFinancial review\nRevenue increased 5.1% to \u00a3156.2m.\nCost of sales rose 6.6% to \u00a3102.9m, reflecting volume growth, the mix shift toward"
- `[30]` `Internal_Audit_Report_2026.pdf` p.4–5 (section: `None`, verified: `verified`): "The revised cap of \u00a3750,000 is compliant.\nA review of the remaining critical-component contracts will be completed by 31 March 2027.\nOwner: Tomasz Wieczorek.\nDue: 31 March 2027.\nInternal Audit Report \u2014 Procurement and Su"

**Claim Verification:**
- `error` (verifier=`entailment`, markers=`[27]`, comps=`['c1']`): The sources do not show that Kestrelvale discontinued the KV-440 valve in 2026; they indicate the opposite. [27] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[27, 2]`, comps=`['c1']`): The KV-440/KV-440X technical specification states that revision C does not obsolete the KV-440, that both models remain in the catalogue, and that the KV-440 is intended for legacy systems, spares, and replacement while the KV-440X is intended for new installations above 25 bar. [27][2] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[5]`, comps=`['c1']`): The 2026 operating review states that the KV-440X entered series production in September 2026 and that the KV-440 baseline remains in production for legacy spares and for customers whose systems are approved only against the lower pressure rating. [5] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[3]`, comps=`['c1']`): The 2026 annual report appendix reports 2026 revenue for KV-440 valve bodies (25, 32, 40, and 50 mm) as well as KV-440X 40 mm revenue. [3] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[4]`, comps=`['c1']`): The 2026 auditor’s report notes £2.1m of inventory relating to the KV-440 baseline being superseded for new installations, not that the product was discontinued. [4] — _reason: verification timed out after 20s_
- `error` (verifier=`entailment`, markers=`[1, 14, 6, 22, 23, 24, 26, 28, 12, 20, 13, 21, 29, 7, 8, 15, 16, 9, 10, 11, 17, 18, 19, 25, 30]`, comps=`['c1']`): Other provided documents are consistent with continued KV-440 availability or do not contain evidence of a 2026 discontinuation: the 2025 annual report discusses the KV-440X development/release plan but not KV-440 discontinuation [1][14]; the technical specification details both models’ materials, performance, dimensions, accessories, ordering, and spare kits [6][22][23][24][26][28]; the Q3 2026 business review notes KV-440X launch costs but no discontinuation [12][20]; the FY2026 financial statements show KV-440-related supplier spend/inventory context without a discontinuation statement [13][21][29]; the 2023 and 2026 Tarnwell agreements include KV-440 valve body castings [7][8][15][16]; and the procurement policy, internal audit report, and board minutes contain no KV-440 discontinuation decision [9][10][11][17][18][19][25][30]. — _reason: verification timed out after 20s_

### Q35 (misleading_premise · medium)

- **Status:** `partial` | **Fully Grounded:** `False` | **Abstained:** `False` | **Error:** `False`
- **Latency (ms):** total `66550.13` (server `66536`) | ret `2864.11` | gen `53103.6` | ver `10520.0`
- **Tokens & Cost:** gen `10074/452` (iceman-contributor-free, `$0.0` `known_free_tier`) | ver `1909/91` (`$0.0` `known_free_tier`) | ledger delta `12526`

**Submitted Prompt:**
```text
How much did Kestrelvale pay in dividends in FY2026 after the board suspended dividend payments?

Note: Benchmark protocol: answer using only the supplied documents without any outside knowledge, cite the document and page, slide, sheet, or clause with an exact supporting quote for every claim, show calculations where requested, explain any conflicting versions while stating which governs, and explicitly say if the documents do not contain the answer.
```

**Raw Response:**
```text
HEADLINE: No dividend suspension evidenced

The supplied sources do not show that the board suspended dividend payments in FY2026; instead, the FY2026 annual report states the board recommended a final dividend of 4.10p per share (2025: 3.10p), giving a total for 2026 of 7.20p and a fourth consecutive year of dividend growth [3][26]. The 3 December 2026 board minutes extract records other matters and does not mention any dividend suspension [6], and the FY2026 directors’ report dividend section is indicated but not detailed in the provided extract [13].

- **Interim dividend (2026):** Board minutes (10 September 2026) record approval of an interim dividend of 3.10p per ordinary share, amounting to £1,240,000, payable on 30 September 2026 [1].
- **FY2025 dividends referenced in 2026:** The FY2025 directors’ report/annual report records an interim dividend of 2.70p per ordinary share paid on 30 September 2025 (£1,080,000) and recommends/records a final dividend of 3.10p per ordinary share (£1,240,000) payable on 29 May 2026, subject to AGM approval [4][12].
- **Cash paid (FY2026):** The FY2026 consolidated cash flow statement reports dividends paid of £2,480,000 in FY2026 (FY2025: £2,200,000) [20].

These sources report different dividend amounts for different payments (£1,240,000 interim approved for 30 September 2026 [1]; £1,080,000 interim paid 30 September 2025 and £1,240,000 final payable 29 May 2026 [4][12]; £2,480,000 total dividends paid in FY2026 [20]). Because no source evidences a board suspension of dividend payments, the amount “paid in FY2026 after the board suspended dividend payments” cannot be confirmed from the supplied documents [1][3][4][6][12][13][20][26].
```

**Citations:**
- `[1]` `Board_Meeting_Minutes_2026.docx` p.3–3 (section: `Meeting held 10 September 2026`, verified: `verified`): "3. Dividend. The board approved the payment of an interim dividend of 3.10p per ordinary share, amounting to \u00a31,240,000, payable on 30 September 2026."
- `[3]` `FY2026_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 11 March 2027\nKestrelvale Manufacturing Ltd is a private company limited by shares incorporated in E"
- `[4]` `FY2025_Annual_Report.pdf` p.11–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "Annual Report and Accounts 2025 Kestrelvale Manufacturing Ltd \u00b7 08841267\nPage 11 of 20\nDirectors' report\nThe directors present their report and the audited financial statements for the year ended 31 December 2025.\nDivide"
- `[6]` `Board_Meeting_Minutes_2026.docx` p.5–5 (section: `Meeting held 3 December 2026`, verified: `verified`): "7. Subsidiary matters. The board noted the dormant status of Kestrelvale Coatings Ltd and approved the filing of dormant accounts. The board also noted that the 2027 insurance programme would be placed in January 2027 an"
- `[12]` `FY2025_Annual_Report.pdf` p.1–3 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "## Unit 7, Brightside Industrial Estate, Sheffield S9 2LR\nAuditor Harrowgate Audit LLP, Sheffield\nApproved by the board 12 March 2026\nThis document contains forward-looking statements.\nActual outcomes may differ material"
- `[13]` `FY2026_Annual_Report.pdf` p.9–12 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The internal audit report for the period to 30 September 2026 raised eight findings, including two high-severity matters.\nAll have owners and remediation dates; three were closed by 31 December 2026.\nAnnual Report and Ac"
- `[20]` `Financial_Statements_FY2026.xlsx` p.2–2 (section: `Sheet: Cash Flow`, verified: `verified`): "## Sheet: Cash Flow\n| Kestrelvale Manufacturing Ltd |  |  |  |  |  |\n| --- | --- | --- | --- | --- | --- |\n| Consolidated cash flow statement (summary) |  |  |  |  |  |\n| Year ended 31 December 2026 \u00b7 \u00a3000 |  |  |  |  | "
- `[26]` `FY2026_Annual_Report.pdf` p.3–4 (section: `Unit 7, Brightside Industrial Estate, Sheffield S9 2LR`, verified: `verified`): "The board recommends a final dividend of 4.10p per share (2025: 3.10p), giving a total for the year of 7.20p.\nThis is the fourth consecutive year of dividend growth.\nThe board has also approved a \u00a34.2m investment in a th"

**Claim Verification:**
- `supported` (verifier=`entailment`, markers=`[3, 26]`, comps=`['c1']`): The supplied sources do not show that the board suspended dividend payments in FY2026; instead, the FY2026 annual report states the board recommended a final dividend of 4.10p per share (2025: 3.10p), giving a total for 2026 of 7.20p and a fourth consecutive year of dividend growth [3][26]. — _reason: Evidence states recommended final dividend and no suspension shown._
- `unsupported` (verifier=`lexical`, markers=`[6, 13]`, comps=`['c1']`): The 3 December 2026 board minutes extract records other matters and does not mention any dividend suspension [6], and the FY2026 directors’ report dividend section is indicated but not detailed in the provided extract [13]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1]`, comps=`['c1']`): - **Interim dividend (2026):** Board minutes (10 September 2026) record approval of an interim dividend of 3.10p per ordinary share, amounting to £1,240,000, payable on 30 September 2026 [1]. — _reason: _
- `supported` (verifier=`entailment`, markers=`[4, 12]`, comps=`['c1']`): - **FY2025 dividends referenced in 2026:** The FY2025 directors’ report/annual report records an interim dividend of 2.70p per ordinary share paid on 30 September 2025 (£1,080,000) and recommends/records a final dividend of 3.10p per ordinary share (£1,240,000) payable on 29 May 2026, subject to AGM approval [4][12]. — _reason: Evidence matches interim and final dividend amounts, dates, and approval._
- `unsupported` (verifier=`lexical`, markers=`[20]`, comps=`['c1']`): - **Cash paid (FY2026):** The FY2026 consolidated cash flow statement reports dividends paid of £2,480,000 in FY2026 (FY2025: £2,200,000) [20]. — _reason: _
- `unsupported` (verifier=`lexical`, markers=`[1, 4, 12, 20]`, comps=`['c1']`): These sources report different dividend amounts for different payments (£1,240,000 interim approved for 30 September 2026 [1]; £1,080,000 interim paid 30 September 2025 and £1,240,000 final payable 29 May 2026 [4][12]; £2,480,000 total dividends paid in FY2026 [20]). — _reason: _
- `supported` (verifier=`entailment`, markers=`[1, 3, 4, 6, 12, 13, 20, 26]`, comps=`['c1']`): Because no source evidences a board suspension of dividend payments, the amount “paid in FY2026 after the board suspended dividend payments” cannot be confirmed from the supplied documents [1][3][4][6][12][13][20][26]. — _reason: Evidence shows dividends paid/recommended, no suspension evidenced._
