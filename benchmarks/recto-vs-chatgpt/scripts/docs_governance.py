"""Procurement policy and internal audit report for the benchmark corpus."""

from __future__ import annotations

import facts as F

P = F.PEOPLE

POLICY = {
    "filename": "Procurement_and_Compliance_Policy.pdf",
    "kind": "pdf",
    "title": "Procurement and Compliance Policy",
    "blocks": [
        ("cover", {
            "company": "Kestrelvale Manufacturing Ltd",
            "doc_type": "Procurement and Compliance Policy",
            "year": "PRO-PR-004 \u00b7 Version 4.2 \u00b7 Effective 1 January 2026",
            "meta": [
                ("Owner", f"{P['head_of_procurement']}, Head of Procurement"),
                ("Approved by", "Board of directors, 3 December 2025"),
                ("Supersedes", "Version 3.1 (effective 1 March 2023)"),
                ("Next review", "January 2028"),
                ("Classification", "Internal"),
            ],
            "footnote": "Printed copies are uncontrolled. The current version is held on the document management "
                        "system.",
        }),
        ("pagebreak",),
        ("h1", "Document control"),
        ("table", {
            "headers": ["Version", "Effective", "Summary of change", "Approved by"],
            "rows": [
                ["2.0", "1 April 2021", "First consolidated procurement policy", "Board"],
                ["3.0", "1 March 2023", "Introduced supplier risk tiers and exception register", "Board"],
                ["3.1", "1 September 2023", "Clarified payment terms and added modern slavery checks", "CFO"],
                ["4.0", "1 January 2025", "Aligned with the group's updated delegation of authority", "Board"],
                ["4.2", "1 January 2026", "Reduced tender threshold; added liability cap floor; extended "
                                          "contract review cycle; new exception escalation", "Board"],
            ],
            "widths": [12, 20, 56, 18],
            "align": ["LEFT", "LEFT", "LEFT", "LEFT"],
        }),
        ("p", "Version 4.2 replaces version 3.1 in its entirety. Version 4.1 was withdrawn before publication "
              "and was never effective."),
        ("h1", "1. Purpose"),
        ("p", "1.1 This policy sets out the minimum standards that apply to the purchase of goods and services by "
              "Kestrelvale Manufacturing Ltd and its subsidiaries. It exists to ensure that the group obtains "
              "value for money, manages supplier risk, complies with its legal and regulatory obligations and "
              "can demonstrate that its decisions are properly authorised."),
        ("p", "1.2 The policy supports the group's obligations under the Bribery Act 2010, the Modern Slavery Act "
              "2015, the Pressure Equipment (Safety) Regulations 2016 and the UK GDPR. It does not replace "
              "those obligations, which apply irrespective of this policy."),
        ("h1", "2. Scope"),
        ("p", "2.1 This policy applies to all employees, contractors and agents who commit the group to "
              "expenditure, and to all purchases of goods and services other than:"),
        ("bullets", [
            "employment contracts and associated payroll costs;",
            "taxes, duties, utilities and statutory fees;",
            "insurance premiums placed through the group's broker;",
            "litigation and professional fees incurred on the instruction of the General Counsel.",
        ]),
        ("p", "2.2 Where a purchase falls within an exception in clause 2.1, the approving director must still "
              "record the commitment in the contract register."),
        ("h1", "3. Definitions"),
        ("p", "3.1 \u201cContract\u201d means any agreement, purchase order or standing arrangement under which the "
              "group becomes liable to pay a supplier, including renewals and extensions."),
        ("p", "3.2 \u201cCritical component\u201d means a component listed in Appendix A, or any component whose "
              "failure could affect the safety, regulatory conformity or continuity of supply of a product sold "
              "by the group."),
        ("p", "3.3 \u201cEstimated annual value\u201d means the greater of the forecast twelve-month spend and the "
              "average annual spend over the preceding three years. For multi-year contracts, the estimated "
              "annual value is calculated on the total contract value divided by the term in years."),
        ("p", "3.4 \u201cSingle source\u201d means an award without competitive tender to a supplier that is the only "
              "practicable source, whether because of proprietary specification, tooling ownership, regulatory "
              "approval or capacity."),
        ("h1", "4. Competitive tendering"),
        ("p", "4.1 All contracts with an estimated annual value of \u00a3150,000 or more must be awarded "
              "following a competitive tender involving at least three suppliers, unless an exception has been "
              "approved under clause 7."),
        ("p", "4.2 Contracts with an estimated annual value below \u00a3150,000 must be awarded on the basis of at "
              "least one written quotation and a documented assessment of value for money."),
        ("p", "4.3 The tender file must contain the specification, the invitation to tender, the responses "
              "received, the evaluation matrix and the award recommendation. It must be retained for seven "
              "years."),
        ("p", "4.4 Where fewer than three suppliers are invited, the reason must be recorded in the tender file "
              "and countersigned by the Head of Procurement."),
        ("p", "4.5 Contracts above \u00a31,500,000 in estimated annual value additionally require approval by the "
              "board, irrespective of the tendering route."),
        ("p", "4.6 Contracts awarded before the effective date of this policy remain valid. They must be brought "
              "into compliance with this policy at the next renewal, extension or material variation, whichever "
              "is earlier. A material variation includes any change to term, price mechanism, liability "
              "provisions or scope."),
        ("p", "4.7 The invitation to tender must be issued to all invited suppliers on the same day, must state "
              "the evaluation criteria and their weightings, and must allow at least ten Business Days for a "
              "response."),
        ("p", "4.8 Tenders must be evaluated by at least two people, one of whom must be independent of the "
              "budget holder. The evaluation must be recorded on the tender evaluation matrix in Appendix E."),
        ("p", "4.9 Unsuccessful suppliers must be offered a debrief on request. The debrief must not disclose "
              "confidential information belonging to another supplier."),
        ("p", "4.10 Emergency purchases required to prevent injury, environmental harm or a stoppage of production "
              "may proceed on a single quotation, provided that written approval is obtained from the site "
              "director within 24 hours and the purchase is reported to the Head of Procurement within five "
              "Business Days."),
        ("h1", "5. Single-source awards"),
        ("p", "5.1 A single-source award may be made only where clause 3.4 applies and the award has been "
              "approved in accordance with clause 5.3."),
        ("p", "5.2 The business case for a single-source award must set out the technical or commercial reason, "
              "the alternatives considered, the proposed price benchmark and the duration of the proposed "
              "award."),
        ("p", "5.3 Single-source awards with an estimated annual value of \u00a3150,000 or more require the "
              "written approval of the Chief Financial Officer and ratification by the Audit Committee at its "
              "next scheduled meeting."),
        ("p", "5.4 A single-source award may not exceed 36 months without a further competition, unless the "
              "Audit Committee approves an extension on a business case that demonstrates continuing "
              "sole-source status."),
        ("p", "5.5 A single-source award must be re-tested against the market at least every 24 months, even "
              "where clause 5.4 permits a longer duration."),
        ("p", "5.6 The Head of Procurement must report all single-source awards above \u00a3150,000 to the "
              "Audit Committee in the quarter in which they are made."),
        ("p", "5.7 Tooling ownership does not by itself justify a single-source award. The business case must "
              "explain why the tooling cannot be transferred to another supplier at reasonable cost."),
        ("h1", "6. Contract terms"),
        ("p", "6.1 All contracts must be in writing and must include the group's standard terms on payment, "
              "termination, audit, anti-bribery, confidentiality, data protection and governing law, or an "
              "approved deviation recorded under clause 7."),
        ("p", "6.2 Contracts must not include automatic renewal clauses exceeding twelve months without a "
              "recorded break option."),
        ("p", "6.3 Supplier payment terms must not exceed 60 days from a valid invoice, and must be no longer "
              "than the terms offered to the group's customers on comparable transactions."),
        ("p", "6.4 Where a contract relates to a critical component and the supplier's liability cap is below "
              "\u00a3500,000, the contract must be approved by the Head of Procurement and by Legal before "
              "signature. The approval must record why a lower cap is acceptable and what other protection "
              "(insurance, tooling ownership, escrow) is in place."),
        ("p", "6.6 Contracts for services that involve the processing of personal data must include a data "
              "processing agreement in the form approved by Legal."),
        ("p", "6.7 Contracts must not be signed by the supplier's sales representative where the value exceeds "
              "\u00a3150,000 per annum; a director or authorised signatory of the supplier must sign."),
        ("p", "6.8 Where a supplier will not accept the group's liability, indemnity or termination terms, the "
              "deviation must be approved under clause 7 and recorded against the contract in the register."),
        ("p", "6.5 Contracts must include the group's right to audit the supplier's quality management system at "
              "least once in any twelve-month period."),
        ("h1", "7. Exceptions"),
        ("p", "7.1 A departure from this policy is permitted only under a documented exception. Exceptions are "
              "not retrospective: an exception must be approved before the commitment is made."),
        ("p", "7.2 Exception requests must be submitted on form PR-07 to the Head of Procurement and must state "
              "the clause departed from, the reason, the value at risk, the compensating controls and the "
              "duration. Exceptions must be approved by the Chief Financial Officer. Exceptions relating to "
              "commitments above \u00a3500,000 must also be approved by the Audit Committee."),
        ("p", "7.3 The Head of Procurement maintains the exception register, which is reported to the Audit "
              "Committee quarterly and summarised in the annual internal audit plan."),
        ("p", "7.4 An exception may be granted for a maximum of twelve months. Renewal requires a new request."),
        ("p", "7.5 The following may not be approved as exceptions: purchases that breach sanctions or export "
              "control law, purchases from a supplier debarred by the group, and any commitment entered into "
              "before approval."),
        ("h1", "8. Purchase orders and invoice control"),
        ("p", "8.1 A purchase order must be raised in the ERP system before goods or services are ordered."),
        ("p", "8.2 A purchase order must be raised before the supplier's invoice is received. Invoices without a "
              "matching purchase order and goods receipt must not be paid."),
        ("p", "8.3 Three-way matching (purchase order, goods receipt, invoice) is required for all purchases "
              "above \u00a35,000. Exceptions must be resolved within ten Business Days."),
        ("p", "8.4 Duplicate payment checks must be run before each payment run. Any suspected duplicate must be "
              "reported to the Group Financial Controller the same day."),
        ("h1", "9. Contract management and review"),
        ("p", "9.1 Every contract must be reviewed at least once every 24 months to confirm that it remains "
              "compliant with this policy, that the commercial terms remain competitive and that the supplier's "
              "risk rating is current."),
        ("p", "9.2 The review must be recorded in the contract register with the date, the reviewer and the "
              "outcome."),
        ("p", "9.3 Contracts without a recorded review date are treated as overdue and must be reviewed within "
              "30 days of identification."),
        ("p", "9.4 Supplier performance must be reviewed at least annually against the metrics in the contract, "
              "including on-time delivery and quality."),
        ("h1", "10. Payment and financial control"),
        ("p", "10.1 Invoices must be approved by an authorised signatory within the delegated limits set out in "
              "the delegation of authority."),
        ("p", "10.2 Payment runs occur twice weekly. Manual payments require dual authorisation."),
        ("p", "10.3 Payment must not be made to a supplier whose bank details have changed within the preceding "
              "ten Business Days unless the change has been verified by call-back to a known contact."),
        ("p", "10.4 Supplier rebates and credits must be accrued in the period to which they relate, in "
              "accordance with the group's accounting policies."),
        ("h1", "11. Modern slavery, sanctions and third-party risk"),
        ("p", "11.1 Suppliers with an annual spend above \u00a3100,000 must provide a modern slavery statement or "
              "written confirmation that they are not required to publish one."),
        ("p", "11.2 All suppliers must be screened against sanctions lists before onboarding and annually "
              "thereafter."),
        ("p", "11.3 Suppliers in the highest risk tier must complete a self-assessment questionnaire annually."),
        ("h1", "12. Roles and responsibilities"),
        ("table", {
            "headers": ["Role", "Responsibility"],
            "rows": [
                ["Board", "Approves this policy and contracts above \u00a31,500,000"],
                ["Audit Committee", "Ratifies single-source awards above \u00a3150,000 and exceptions above \u00a3500,000"],
                ["Chief Financial Officer", "Approves exceptions; approves single-source business cases"],
                ["Head of Procurement", "Owns this policy, maintains the contract and exception registers"],
                ["Legal", "Approves non-standard liability and termination terms"],
                ["Budget holders", "Raise purchase orders and confirm receipt of goods"],
                ["Internal Audit", "Tests compliance and reports to the Audit Committee"],
            ],
            "widths": [30, 70],
            "align": ["LEFT", "LEFT"],
        }),
        ("h1", "13. Non-compliance"),
        ("p", "13.1 A breach of this policy may be treated as a disciplinary matter. A breach involving fraud or "
              "bribery will be referred to the General Counsel and, where appropriate, to the police."),
        ("p", "13.2 A contract entered into without the required approval remains binding on the group. The "
              "approving director is responsible for regularising the position and reporting it under clause "
              "7."),
        ("h1", "14. Records and retention"),
        ("p", "14.1 Tender files, contract records, exception requests and supplier due diligence must be held "
              "in the contract management system, not in personal drives or email folders."),
        ("p", "14.2 Records must be retained for seven years after the end of the contract, or longer where "
              "litigation, a regulatory inquiry or a retention obligation requires it."),
        ("p", "14.3 Records relating to pressure equipment must be retained for ten years in accordance with "
              "the group's product compliance procedure."),
        ("p", "14.4 Records may be destroyed only in accordance with the retention schedule and with the "
              "approval of the Company Secretary."),
        ("h1", "15. Review"),
        ("p", "15.1 This policy is reviewed at least every 24 months, or earlier if there is a material change in "
              "law, organisational structure or risk appetite."),
        ("p", "15.2 Proposed changes must be consulted on with the Audit Committee and the senior leadership "
              "team before approval by the board."),
        ("p", "15.3 A change to a threshold in this policy applies only to commitments made after the effective "
              "date of the change. Commitments already made are governed by the policy in force when they were "
              "made, subject to clause 4.6."),
        ("pagebreak",),
        ("h1", "Appendix A \u2014 Critical components"),
        ("p", "The following categories are designated critical components for the purposes of clause 6.4. The "
              "list is maintained by the Head of Procurement and reviewed annually with Engineering."),
        ("table", {
            "headers": ["Category", "Examples", "Rationale"],
            "rows": [
                ["Polymer seals", "PS-220, PS-310 seal kits", "Pressure containment; failure mode is leakage"],
                ["Valve bodies", "KV-440, KV-440X castings", "Pressure containment; PED category II and III"],
                ["Manifold assemblies", "FH-90, FH-120", "System integrity; no redundancy in service"],
                ["Coatings for potable water", "Zylex 300", "Regulatory approval; WRAS listing"],
                ["Actuators and control packs", "AC-40", "Fail-safe operation"],
            ],
            "widths": [30, 36, 44],
            "align": ["LEFT", "LEFT", "LEFT"],
        }),
        ("h1", "Appendix B \u2014 Exception request (form PR-07)"),
        ("p", "The form requires: requester and date; clause departed from; supplier and contract reference; "
              "estimated annual and total value; reason for the departure; alternatives considered; "
              "compensating controls; duration requested; CFO approval; Audit Committee approval where the "
              "commitment exceeds \u00a3500,000; and the register entry number."),
        ("p", "An exception request that omits the value at risk or the compensating controls is returned "
              "unapproved. The register entry is created only when approval is complete."),
        ("h1", "Appendix C \u2014 Summary of changes in version 4.2"),
        ("table", {
            "headers": ["Clause", "Version 3.1", "Version 4.2"],
            "rows": [
                ["4.1 tender threshold", "\u00a3250,000", "\u00a3150,000"],
                ["4.4 fewer than three suppliers", "Not addressed", "Countersignature required"],
                ["4.5 board approval", "\u00a32,000,000", "\u00a31,500,000"],
                ["5.4 single-source duration", "Not limited", "36 months unless Audit Committee approves"],
                ["6.4 liability cap floor", "No floor", "\u00a3500,000 for critical components"],
                ["7.2 exception escalation", "CFO only", "CFO; Audit Committee above \u00a3500,000"],
                ["9.1 contract review cycle", "36 months", "24 months"],
                ["10.3 bank detail changes", "Not addressed", "Ten Business Days and call-back"],
            ],
            "widths": [26, 34, 40],
            "align": ["LEFT", "LEFT", "LEFT"],
        }),
        ("p", "Where this summary differs from the operative clause, the operative clause prevails."),
        ("h1", "Appendix D \u2014 Delegation of authority"),
        ("p", "The following limits apply to the approval of expenditure and contracts. A person may not "
              "approve expenditure that exceeds their limit, and may not split a commitment to remain within "
              "a limit."),
        ("table", {
            "headers": ["Role", "Single purchase", "Contract value (annual)", "Notes"],
            "rows": [
                ["Budget holder", "\u00a310,000", "\u00a350,000", "Must have budget available"],
                ["Department head", "\u00a350,000", "\u00a3150,000", "Two quotes required"],
                ["Head of Procurement", "\u00a3150,000", "\u00a3500,000", "Tender file required"],
                ["Chief Financial Officer", "\u00a3500,000", "\u00a31,500,000", "Business case required"],
                ["Board", "Above \u00a3500,000", "Above \u00a31,500,000", "Resolution required"],
            ],
            "widths": [26, 20, 26, 28],
            "align": ["LEFT", "RIGHT", "RIGHT", "LEFT"],
        }),
        ("h1", "Appendix E \u2014 Tender evaluation criteria"),
        ("table", {
            "headers": ["Criterion", "Weight", "Evidence required"],
            "rows": [
                ["Technical capability and specification compliance", "30%", "Samples, test reports, certifications"],
                ["Quality systems and traceability", "15%", "ISO 9001 certificate, audit result"],
                ["Price and total cost of ownership", "30%", "Priced schedule, freight, tooling, payment terms"],
                ["Delivery performance and capacity", "15%", "Historical OTD, capacity statement"],
                ["Financial stability and compliance", "10%", "Filed accounts, sanctions and modern slavery checks"],
            ],
            "widths": [46, 12, 42],
            "align": ["LEFT", "RIGHT", "LEFT"],
        }),
        ("p", "A tender that fails any mandatory pass criterion (specification compliance, sanctions clearance, "
              "modern slavery evidence) is excluded before scoring. Scores are recorded to one decimal place "
              "and moderated by the evaluation panel."),
        ("h1", "Appendix F \u2014 Records retention"),
        ("table", {
            "headers": ["Record", "Retention", "Owner"],
            "rows": [
                ["Tender file", "7 years after contract end", "Procurement"],
                ["Signed contract", "7 years after contract end", "Legal"],
                ["Exception request (PR-07)", "7 years", "Procurement"],
                ["Supplier due diligence", "Duration of contract plus 3 years", "Procurement"],
                ["Pressure equipment test records", "10 years", "Quality"],
                ["Payment and invoice records", "6 years", "Finance"],
            ],
            "widths": [40, 36, 24],
            "align": ["LEFT", "LEFT", "LEFT"],
        }),
    ],
}


AUDIT = {
    "filename": "Internal_Audit_Report_2026.pdf",
    "kind": "pdf",
    "title": "Internal Audit Report \u2014 Procurement and Supplier Payments",
    "blocks": [
        ("cover", {
            "company": "Kestrelvale Manufacturing Ltd",
            "doc_type": "Internal Audit Report",
            "year": "Procurement and supplier payments \u00b7 Period 1 January to 30 September 2026",
            "meta": [
                ("Report reference", "IA-2026-04"),
                ("Report date", "28 November 2026"),
                ("Audit lead", P["head_of_internal_audit"]),
                ("Audit Committee", "10 September 2026 (interim), 3 December 2026 (final)"),
                ("Classification", "Internal \u2014 restricted"),
            ],
            "footnote": "This report was prepared for the Audit Committee. It is not a substitute for the "
                        "external auditor's opinion.",
        }),
        ("pagebreak",),
        ("h1", "1. Executive summary"),
        ("p", "This review assessed the design and operating effectiveness of controls over procurement and "
              "supplier payments for the period 1 January to 30 September 2026. The review covered the "
              "Sheffield and Leeds sites and the group procurement function, and was performed against the "
              "Procurement and Compliance Policy PRO-PR-004 version 4.2."),
        ("p", "We identified eight findings: two high, four medium and two low. Two findings (F-01 and F-04) "
              "relate to the same supplier relationship and, taken together, represent a control gap that the "
              "group should close before the next contract review cycle. Management has accepted all eight "
              "findings and has provided owners and remediation dates."),
        ("table", {
            "caption": "Summary of findings",
            "headers": ["Ref", "Finding", "Severity", "Status at report date"],
            "rows": [
                ["F-01", "Principal polymer contract not competitively tendered since 2019", "High", "Accepted"],
                ["F-02", "FY2026 supplier rebate not accrued at 30 September 2026", "Medium", "Accepted"],
                ["F-03", "Purchase orders raised after invoice receipt (3 of 25 sampled)", "Medium", "Accepted"],
                ["F-04", "Liability cap below policy floor for a critical component supplier", "High", "Partly remediated"],
                ["F-05", "Eleven suppliers without a modern slavery statement", "Low", "Accepted"],
                ["F-06", "Duplicate payment to Brightwell Logistics Ltd", "Medium", "Remediated"],
                ["F-07", "Contract register incomplete for seven records", "Low", "Accepted"],
                ["F-08", "Repeat: stock count variance at Sheffield", "High", "Accepted"],
            ],
            "widths": [10, 58, 14, 18],
            "align": ["LEFT", "LEFT", "LEFT", "LEFT"],
        }),
        ("p", "F-08 was raised as a high finding in the 2024 review and was reported as closed in 2025. Its "
              "recurrence indicates that the corrective action taken in 2025 addressed the symptom rather than "
              "the cause, and we have therefore classified it as a repeat finding."),
        ("h1", "2. Scope, approach and sampling"),
        ("p", "2.1 The scope covered: supplier onboarding and due diligence; competitive tendering and "
              "single-source approvals; contract terms and liability caps; purchase order discipline; invoice "
              "matching and payment; duplicate payment controls; supplier rebates; and contract register "
              "completeness."),
        ("p", "2.2 We interviewed eleven staff, reviewed 34 documents and tested a sample of 25 purchase orders "
              "with a total value of \u00a34.2m. The sample was selected using a risk-based approach that "
              "weighted higher-value and single-source transactions."),
        ("p", "2.3 We also recalculated the supplier rebate entitlement for the year to 30 September 2026 and "
              "agreed a sample of supplier statements to the ledger."),
        ("table", {
            "caption": "Sample profile",
            "headers": ["Population", "Value (\u00a3000)", "Sample", "Sample value (\u00a3000)"],
            "rows": [
                ["Purchase orders, all suppliers", "71,480", "17", "3,120"],
                ["Purchase orders, single source", "22,940", "8", "1,080"],
                ["Contracts above \u00a3150,000 per annum", "38,600", "6", "n/a"],
                ["Supplier statements", "17,940", "4", "9,460"],
            ],
            "widths": [44, 20, 14, 22],
            "align": ["LEFT", "RIGHT", "RIGHT", "RIGHT"],
        }),
        ("p", "2.4 The audit was performed in accordance with the International Standards for the Professional "
              "Practice of Internal Auditing. We did not rely on the work of the external auditor."),
        ("p", "2.5 Scope limitations. We were not granted access to the supplier's own cost data, and we "
              "therefore could not verify whether the Charges are cost-reflective. We did not review the "
              "accuracy of the external auditor's work, and we did not test the completeness of the contract "
              "register against the general ledger beyond the sample described above. Two contracts held by "
              "the former coatings business, which was sold in 2024, were excluded from scope."),
        ("p", "2.6 Inherent risk assessment. Procurement was assessed as a high inherent risk area because "
              "of the concentration of spend, the value of single-source arrangements, the number of "
              "contracts that pre-date the current policy, and the change of ERP system during the period. "
              "Accounts payable was assessed as medium risk, reflecting the volume of transactions and the "
              "manual elements of the payment process. Inventory was included in scope only to the extent "
              "that it interacts with supplier receipts and the stock variance finding."),
        ("p", "2.7 Criteria. The criteria for the review were the Procurement and Compliance Policy "
              "PRO-PR-004 version 4.2, the delegation of authority, the group's inventory procedure, and "
              "the applicable requirements of the Bribery Act 2010 and the Modern Slavery Act 2015."),
        ("p", "2.8 We assessed the design of each control and then tested its operating effectiveness. Where "
              "a control was not documented, we treated it as not designed, even if practice appeared "
              "consistent with the intended control."),
        ("h1", "3. Detailed findings"),
        ("h2", "F-01 \u2014 Principal polymer contract not competitively tendered (High)"),
        ("p", "Condition. The group's supply agreement with Tarnwell Polymers Ltd, with an estimated five-year "
              "value of \u00a391.2m, has not been subject to competitive tender since 2019. The agreement dated "
              "1 March 2023 was awarded as a single-source continuation."),
        ("p", "Criteria. Clause 4.1 of PRO-PR-004 requires a competitive tender for contracts with an estimated "
              "annual value of \u00a3150,000 or more. Clause 4.6 permits existing contracts to continue until "
              "the next renewal, extension or material variation."),
        ("p", "Cause. The supplier holds customer-owned tooling for 38 valve-body part numbers and is the only "
              "approved source for two FFKM compounds. The business case for single-source status was "
              "documented in 2019 but has not been refreshed."),
        ("p", "Effect. The group cannot demonstrate that the Charges are competitive. Benchmarking performed "
              "during this review suggests that the 4.0 per cent reduction agreed in 2026 brings the Charges "
              "broadly into line with the market median, but the group has no competitive evidence beyond that "
              "benchmark."),
        ("p", "Recommendation. Before 31 March 2027, prepare a refreshed single-source business case that "
              "includes a market benchmark, a should-cost model and an exit assessment covering tooling "
              "transfer. Present it to the Audit Committee for ratification under clause 5.3."),
        ("p", "Management response. Accepted. The Head of Procurement will commission an independent should-cost "
              "review in the first quarter of 2027 and present the business case to the Audit Committee in "
              "April 2027. Owner: Tomasz Wieczorek. Due: 30 April 2027."),
        ("h2", "F-02 \u2014 FY2026 rebate not accrued (Medium)"),
        ("p", "Condition. Under the revised agreement the rebate for the Contract Year ending 28 February 2027 "
              "is 1.0 per cent of annual invoiced value above \u00a315.0m. At 30 September 2026 the invoiced "
              "value was \u00a317.94m on an annualised basis and no rebate had been accrued in the management "
              "accounts. The expected rebate is \u00a3179,400."),
        ("p", "Criteria. Clause 10.4 of PRO-PR-004 requires rebates and credits to be accrued in the period to "
              "which they relate. IAS 1 requires expenses to be recognised on an accruals basis."),
        ("p", "Cause. The rebate was previously calculated manually at the Contract Year end and no monthly "
              "accrual process was established after the variation deed was signed."),
        ("p", "Effect. Management accounts for the nine months to 30 September 2026 overstate cost of sales by "
              "approximately \u00a3134,550 (nine-twelfths of the annual rebate). The effect on the full year is "
              "expected to be corrected by the year-end accrual."),
        ("p", "Recommendation. Establish a monthly rebate accrual from November 2026 and reconcile it to the "
              "supplier statement at each quarter end."),
        ("p", "Management response. Accepted. A monthly accrual was implemented from the November 2026 close. "
              "The full-year rebate of \u00a3179,400 has been recognised in the draft 2026 financial statements. "
              "Owner: Jonathan Peel. Due: 31 December 2026."),
        ("h2", "F-03 \u2014 Purchase orders raised after invoice receipt (Medium)"),
        ("p", "Condition. In 3 of 25 sampled purchase orders, the purchase order was created after the supplier "
              "invoice was received. The affected orders were PO-2026-0412, PO-2026-0788 and PO-2026-1043, with "
              "a combined value of \u00a3284,600. In the most extreme case the purchase order was raised nine "
              "days after the invoice date."),
        ("p", "Criteria. Clause 8.2 of PRO-PR-004 requires a purchase order to be raised before the supplier's "
              "invoice is received, and prohibits payment where there is no matching purchase order."),
        ("p", "Cause. Two of the three orders related to emergency spares raised by the maintenance team outside "
              "normal hours; the third was a catalogue purchase where the invoice arrived before the requisition "
              "was processed."),
        ("p", "Effect. The three-way match control was bypassed, and the group has no independent evidence that "
              "the prices charged were those agreed. No price discrepancy was identified on testing."),
        ("p", "Recommendation. Restrict the maintenance team's ability to raise retrospective purchase orders, "
              "and require a logged exception where this occurs."),
        ("p", "Management response. Accepted. A retrospective purchase order report will be reviewed weekly by "
              "the Group Financial Controller. Owner: Jonathan Peel. Due: 31 January 2027."),
        ("h2", "F-04 \u2014 Liability cap below policy floor (High)"),
        ("p", "Condition. The liability cap in the original Tarnwell agreement was \u00a3250,000. Polymer seals "
              "and valve bodies are designated critical components in Appendix A of PRO-PR-004, for which "
              "clause 6.4 requires a cap of at least \u00a3500,000 or a documented approval of a lower cap. No "
              "such approval was recorded. The variation deed dated 18 June 2026 raises the cap to "
              "\u00a3750,000 with effect from 1 July 2026."),
        ("p", "Criteria. Clause 6.4 of PRO-PR-004; clause 11.2 of the original agreement."),
        ("p", "Cause. The original agreement predates the policy, and the clause 6.4 requirement was not applied "
              "retrospectively when version 4.2 took effect."),
        ("p", "Effect. For the period 1 January to 30 June 2026 the group retained less contractual protection "
              "than its own policy requires. The exposure is unquantified but is mitigated by the supplier's "
              "\u00a35.0m product liability insurance."),
        ("p", "Recommendation. Record the position in the exception register for the period before 1 July 2026, "
              "and confirm that all critical-component contracts meet clause 6.4 at the next review."),
        ("p", "Management response. Accepted. The exception is recorded as EX-2026-03. The revised cap of "
              "\u00a3750,000 is compliant. A review of the remaining critical-component contracts will be "
              "completed by 31 March 2027. Owner: Tomasz Wieczorek. Due: 31 March 2027."),
        ("h2", "F-05 \u2014 Modern slavery statements (Low)"),
        ("p", "Condition. Eleven suppliers with annual spend above \u00a3100,000 had not provided a modern "
              "slavery statement or a written confirmation that they are not required to publish one."),
        ("p", "Criteria. Clause 11.1 of PRO-PR-004; section 54 of the Modern Slavery Act 2015."),
        ("p", "Effect. The group cannot demonstrate that it has performed the required due diligence for those "
              "suppliers. No evidence of forced labour was identified."),
        ("p", "Recommendation. Suspend new awards to the affected suppliers until evidence is received, and "
              "report progress to the Audit Committee quarterly."),
        ("p", "Management response. Accepted. Requests were issued on 30 October 2026; seven responses received. "
              "Owner: Tomasz Wieczorek. Due: 31 January 2027."),
        ("h2", "F-06 \u2014 Duplicate payment (Medium)"),
        ("p", "Condition. A duplicate payment of \u00a338,400 was made to Brightwell Logistics Ltd in August "
              "2026 for the same invoice number submitted under two different purchase orders. The duplicate "
              "was identified by the supplier and repaid on 14 November 2026."),
        ("p", "Criteria. Clause 8.4 of PRO-PR-004 requires duplicate payment checks before each payment run."),
        ("p", "Cause. The duplicate check was configured to compare invoice number only within the same vendor "
              "account, and the second invoice had been posted to a different vendor sub-account created during "
              "the ERP migration."),
        ("p", "Effect. A temporary cash outflow of \u00a338,400. No loss arose because the amount was recovered, "
              "but the control failure is material to the payment cycle."),
        ("p", "Recommendation. Reconfigure the duplicate payment report to compare invoice number, amount and "
              "date across all vendor sub-accounts."),
        ("p", "Management response. Accepted and implemented on 20 November 2026. Owner: Jonathan Peel. "
              "Status: closed."),
        ("h2", "F-07 \u2014 Contract register incomplete (Low)"),
        ("p", "Condition. Seven of 42 records in the contract register had no review date, and five of those had "
              "no signed contract attached."),
        ("p", "Criteria. Clauses 9.1 to 9.3 of PRO-PR-004."),
        ("p", "Effect. The group cannot demonstrate that those contracts remain compliant or competitive."),
        ("p", "Recommendation. Complete the register and assign review dates; report completion to the Audit "
              "Committee."),
        ("p", "Management response. Accepted. Four records completed; three remain outstanding. Owner: Tomasz "
              "Wieczorek. Due: 31 January 2027."),
        ("h2", "F-08 \u2014 Stock count variance at Sheffield (High, repeat)"),
        ("p", "Condition. The cycle count programme at Sheffield identified a net variance of \u00a396,300 in the "
              "nine months to 30 September 2026, of which \u00a361,400 related to FFKM seal components. The "
              "variance exceeds the \u00a350,000 tolerance set by the Audit Committee."),
        ("p", "Criteria. The group's inventory procedure requires variances above \u00a350,000 to be investigated "
              "and reported to the Audit Committee within 30 days."),
        ("p", "Cause. The variance appears to arise from unrecorded scrap and from the transfer of stock to the "
              "Leeds site without a matching stock transfer order."),
        ("p", "Effect. Inventory may be overstated. The investigation is ongoing at the date of this report and "
              "the recoverable amount has not been determined."),
        ("p", "Recommendation. Complete the investigation, quantify the adjustment, and implement a stock "
              "transfer control that blocks despatch without a transfer order."),
        ("p", "Management response. Accepted. Investigation ongoing; a stock transfer control was implemented in "
              "October 2026. Owner: Rebecca Thorne. Due: 31 January 2027."),
        ("h1", "4. Control testing results"),
        ("p", "4.1 The table below summarises the controls tested, the sample size and the conclusion for each. "
              "A conclusion of \u201cpartially effective\u201d indicates that the control operated in some but not "
              "all sampled instances."),
        ("table", {
            "caption": "Control testing summary",
            "headers": ["Control", "Test", "Sample", "Exceptions", "Conclusion"],
            "rows": [
                ["C-01 tender route", "Contract has a tender file or approved exception", "6", "3", "Partially effective"],
                ["C-02 single-source approval", "CFO approval and Audit Committee ratification", "8", "1", "Partially effective"],
                ["C-03 liability cap", "Cap meets clause 6.4 or exception recorded", "6", "2", "Ineffective"],
                ["C-04 contract review", "Review within 24 months", "12", "5", "Ineffective"],
                ["C-05 purchase order timing", "PO raised before invoice", "25", "3", "Partially effective"],
                ["C-06 three-way match", "PO, receipt and invoice agree", "25", "0", "Effective"],
                ["C-07 duplicate payment", "Duplicate check performed", "6 payment runs", "1", "Partially effective"],
                ["C-08 rebate accrual", "Monthly accrual calculated and reviewed", "9 months", "9", "Ineffective"],
                ["C-09 modern slavery", "Statement or exemption held", "20", "11", "Ineffective"],
                ["C-10 bank detail change", "Call-back verification performed", "4", "0", "Effective"],
            ],
            "widths": [20, 42, 12, 12, 20],
            "align": ["LEFT", "LEFT", "RIGHT", "RIGHT", "LEFT"],
        }),
        ("p", "4.2 Four controls are assessed as ineffective. Two of those (C-03 and C-04) relate to contracts "
              "that pre-date the current policy, which is a mitigating factor but does not remove the "
              "requirement to remediate. C-08 and C-09 are process failures that can be corrected quickly."),
        ("h1", "5. IT general controls and reporting"),
        ("p", "5.1 The ERP migration completed in March 2026 created 14 duplicate vendor sub-accounts, three of "
              "which were used for trading in the period. Access to the vendor master file is restricted to "
              "four users in finance; we found no evidence of unauthorised changes."),
        ("p", "5.2 The duplicate payment report compares invoice number, amount and supplier within a single "
              "vendor account. It does not compare across sub-accounts, which is the cause of F-06. Management "
              "has reconfigured the report."),
        ("p", "5.3 Spend analytics are produced monthly from the ERP and reconciled to the general ledger. We "
              "reperformed the reconciliation for three months and found no differences above \u00a31,000."),
        ("p", "5.4 The contract register is maintained in a spreadsheet rather than in the ERP. Spreadsheet "
              "controls (version control, access restriction, change log) are weak, and we recommend that the "
              "register move to the contract management module during 2027."),
        ("p", "5.5 We did not identify any evidence of fraud. Our procedures included journal entry testing, "
              "review of payments to suppliers sharing bank details with employees, and review of the "
              "exception register. No matters were identified."),
        ("h1", "6. Follow-up of prior year findings"),
        ("table", {
            "headers": ["Prior ref", "Finding", "Reported status", "Audit conclusion"],
            "rows": [
                ["IA-2024-07", "Stock count variance above tolerance", "Closed 2025", "Reopened \u2014 recurred (F-08)"],
                ["IA-2025-02", "Contract register incomplete", "Closed 2025", "Partially closed \u2014 see F-07"],
                ["IA-2025-05", "Supplier onboarding missing sanctions check", "Closed 2025", "Closed \u2014 verified"],
                ["IA-2025-08", "No documented tender debriefs", "Closed 2025", "Closed \u2014 verified"],
            ],
            "widths": [16, 44, 20, 26],
            "align": ["LEFT", "LEFT", "LEFT", "LEFT"],
        }),
        ("p", "6.1 The recurrence of the stock variance finding indicates that the 2025 corrective action "
              "addressed the counting process but not the stock transfer process between sites."),
        ("h1", "7. Management response summary"),
        ("table", {
            "headers": ["Ref", "Owner", "Due date", "Accepted"],
            "rows": [
                ["F-01", "Head of Procurement", "30 April 2027", "Yes"],
                ["F-02", "Group Financial Controller", "31 December 2026", "Yes"],
                ["F-03", "Group Financial Controller", "31 January 2027", "Yes"],
                ["F-04", "Head of Procurement", "31 March 2027", "Yes"],
                ["F-05", "Head of Procurement", "31 January 2027", "Yes"],
                ["F-06", "Group Financial Controller", "Closed 20 November 2026", "Yes"],
                ["F-07", "Head of Procurement", "31 January 2027", "Yes"],
                ["F-08", "Chief Financial Officer", "31 January 2027", "Yes"],
            ],
            "widths": [12, 36, 32, 20],
            "align": ["LEFT", "LEFT", "LEFT", "LEFT"],
        }),
        ("h1", "8. Distribution and timing"),
        ("p", "8.1 A draft of this report was issued to the Chief Financial Officer and the Head of Procurement on "
              "6 November 2026. Management responses were received on 20 November 2026 and are incorporated "
              "without material change."),
        ("p", "8.2 The final report was issued to the Chair of the Audit Committee on 28 November 2026 and "
              "presented to the board on 3 December 2026."),
        ("p", "8.3 In accordance with the internal audit charter, a follow-up review will be performed six months "
              "after the last remediation date and reported to the Audit Committee."),
        ("h1", "9. Positive observations"),
        ("p", "4.1 Supplier onboarding due diligence was performed consistently for all 14 suppliers onboarded "
              "during the period, including sanctions screening and bank detail verification by call-back."),
        ("p", "4.2 The contract register remediation programme increased the proportion of addressable spend "
              "covered by a recorded contract from 88.7 per cent to 94.1 per cent during the period."),
        ("p", "4.3 Payment approval limits were applied correctly in all 25 sampled transactions, and no payment "
              "was made outside the delegated authority."),
        ("h1", "10. Basis of severity ratings"),
        ("table", {
            "headers": ["Severity", "Definition"],
            "rows": [
                ["High", "Control failure with actual or likely material financial, regulatory or safety impact; "
                         "Audit Committee attention required"],
                ["Medium", "Control failure with limited financial impact or a compensating control in place; "
                           "remediation within one quarter"],
                ["Low", "Control weakness with no identified loss; remediation within two quarters"],
            ],
            "widths": [16, 84],
            "align": ["LEFT", "LEFT"],
        }),
        ("h1", "11. Appendix A \u2014 Purchase order sample"),
        ("table", {
            "headers": ["PO number", "Supplier", "Value (\u00a3)", "PO date", "Invoice date", "Exception"],
            "rows": [
                ["PO-2026-0408", "Tarnwell Polymers Ltd", "184,200", "12 May 2026", "18 May 2026", "None"],
                ["PO-2026-0412", "Tarnwell Polymers Ltd", "96,400", "29 May 2026", "20 May 2026", "Retrospective PO"],
                ["PO-2026-0455", "Aalton Steel Group", "312,800", "03 Jun 2026", "09 Jun 2026", "None"],
                ["PO-2026-0601", "Kensington Elastomers Ltd", "74,900", "21 Jul 2026", "27 Jul 2026", "None"],
                ["PO-2026-0788", "Brightwell Logistics Ltd", "58,200", "14 Aug 2026", "06 Aug 2026", "Retrospective PO"],
                ["PO-2026-1043", "Tarnwell Polymers Ltd", "130,000", "02 Sep 2026", "24 Aug 2026", "Retrospective PO"],
                ["PO-2026-1102", "Aalton Steel Group", "241,600", "18 Sep 2026", "24 Sep 2026", "None"],
            ],
            "widths": [18, 32, 16, 14, 14, 18],
            "align": ["LEFT", "LEFT", "RIGHT", "LEFT", "LEFT", "LEFT"],
        }),
        ("p", "The appendix lists only the transactions referred to in the findings. The full sample working "
              "papers are retained by Internal Audit for seven years."),
        ("h1", "12. Appendix B \u2014 Contract register test results"),
        ("p", "Twelve of the 42 records in the contract register were tested. The table records the condition "
              "found against each record. \u201cReview overdue\u201d means that no review was recorded within the "
              "24-month cycle required by clause 9.1."),
        ("table", {
            "headers": ["Contract", "Supplier", "Annual value (\u00a3000)", "Review date", "Condition"],
            "rows": [
                ["KML-TP-2023-01", "Tarnwell Polymers Ltd", "17,940", "18 Jun 2026", "Compliant"],
                ["KML-AS-2022-04", "Aalton Steel Group", "21,360", "07 Nov 2025", "Compliant"],
                ["KML-BL-2024-02", "Brightwell Logistics Ltd", "9,480", "22 Jan 2026", "Compliant"],
                ["KML-KE-2024-01", "Kensington Elastomers Ltd", "6,220", "14 Apr 2026", "Compliant"],
                ["KML-CT-2021-06", "Corrin Castings Ltd", "4,120", "None recorded", "No review date"],
                ["KML-VS-2021-03", "Vale Surface Treatment Ltd", "1,840", "None recorded", "No review date"],
                ["KML-PT-2022-09", "Pemberton Testing Services Ltd", "980", "12 Feb 2025", "Compliant"],
                ["KML-EN-2023-11", "Enfield Energy Supply", "2,410", "30 Sep 2026", "Compliant"],
                ["KML-HA-2024-06", "Harrowgate Audit LLP", "134", "11 Mar 2027", "Compliant"],
                ["KML-CA-2025-02", "Carter IT Services", "1,260", "None recorded", "No signed copy"],
                ["KML-WS-2025-04", "Wessex Warehousing", "640", "03 Mar 2026", "Compliant"],
                ["KML-RB-2024-08", "Redbrook Insurance Brokers", "210", "None recorded", "No review date"],
            ],
            "widths": [20, 30, 18, 16, 16],
            "align": ["LEFT", "LEFT", "RIGHT", "LEFT", "LEFT"],
        }),
        ("p", "Three of the twelve records tested had no review date and one had no signed copy. This is "
              "consistent with finding F-07, which records seven incomplete records across the full "
              "population of 42."),
        ("h1", "13. Appendix C \u2014 Glossary"),
        ("table", {
            "headers": ["Term", "Meaning"],
            "rows": [
                ["CFO", "Chief Financial Officer"],
                ["Critical component", "A component designated in Appendix A of PRO-PR-004"],
                ["DAP / DDP", "Incoterms 2020 delivery terms (delivered at place / delivered duty paid)"],
                ["OTD", "On-time delivery, measured on order lines delivered in full and on time"],
                ["PO", "Purchase order"],
                ["PPM", "Defective parts per million"],
                ["Single source", "An award without competitive tender to the only practicable supplier"],
                ["Three-way match", "Agreement of purchase order, goods receipt and invoice before payment"],
            ],
            "widths": [24, 76],
            "align": ["LEFT", "LEFT"],
        }),
        ("h1", "14. Appendix D \u2014 Audit team and independence"),
        ("p", "The review was led by Fiona Adeyemi, Head of Internal Audit, supported by one internal auditor and "
              "one co-source specialist from Marchmont Advisory. The co-source specialist did not perform work "
              "on any supplier with which they had a relationship, and no member of the team had an operational "
              "role in procurement or accounts payable during the period reviewed."),
        ("p", "Internal Audit reports functionally to the Audit Committee and administratively to the Chief "
              "Financial Officer. The Head of Internal Audit has unrestricted access to the Chair of the Audit "
              "Committee."),
        ("h1", "15. Appendix E \u2014 Exception register extract"),
        ("p", "The exception register contained four live entries at 30 September 2026. The extract below "
              "records the entries relevant to this review. Each entry records the clause departed from, the "
              "approver and the expiry date."),
        ("table", {
            "headers": ["Ref", "Clause", "Subject", "Approved by", "Expires"],
            "rows": [
                ["EX-2026-01", "4.1", "Emergency spares order, Leeds", "CFO", "30 Apr 2026 (expired)"],
                ["EX-2026-02", "6.3", "Payment terms of 75 days, Wessex Warehousing", "CFO", "31 Dec 2026"],
                ["EX-2026-03", "5.3 and 6.4", "Single-source continuation and sub-floor liability cap, "
                                                     "Tarnwell Polymers Ltd", "Board; ratified by Audit "
                                                                               "Committee 7 May 2026", "30 Jun 2026 (lapsed on deed)"],
                ["EX-2026-04", "8.2", "Retrospective purchase orders, maintenance", "CFO", "31 Mar 2027"],
            ],
            "widths": [14, 14, 40, 20, 18],
            "align": ["LEFT", "LEFT", "LEFT", "LEFT", "LEFT"],
        }),
        ("p", "15.1 EX-2026-02 permits payment terms of 75 days, which exceeds the 60-day maximum in clause "
                "6.3. The exception is within the CFO's authority because the annual value is below "
                "\u00a3500,000. We have not raised a finding, but we note that the exception should not be "
                "renewed without a review of the commercial justification."),
        ("p", "15.2 EX-2026-04 was raised after the audit period and is included for completeness. It "
                "post-dates finding F-03 and indicates that retrospective purchase orders have continued "
                "since the period end."),
        ("h1", "16. Appendix F \u2014 Remediation timeline"),
        ("table", {
            "headers": ["Date", "Milestone", "Owner"],
            "rows": [
                ["20 Nov 2026", "Duplicate payment report reconfigured (F-06 closed)", "Group Financial Controller"],
                ["30 Nov 2026", "Monthly rebate accrual live (F-02)", "Group Financial Controller"],
                ["31 Dec 2026", "Full-year rebate recognised in the 2026 accounts", "Group Financial Controller"],
                ["31 Jan 2027", "Retrospective PO report, modern slavery evidence, register completion", "Procurement; Finance"],
                ["28 Feb 2027", "Stock variance investigation concluded", "Chief Financial Officer"],
                ["31 Mar 2027", "Critical-component liability caps reviewed (F-04)", "Head of Procurement"],
                ["30 Apr 2027", "Single-source business case to Audit Committee (F-01)", "Head of Procurement"],
                ["Q3 2027", "Follow-up review reported to Audit Committee", "Internal Audit"],
            ],
            "widths": [18, 58, 24],
            "align": ["LEFT", "LEFT", "LEFT"],
        }),
        ("p", "16.1 The timeline assumes that no further findings are raised in the follow-up review. Any "
                "finding that remains open at the follow-up date will be escalated to the Audit Committee "
                "as a repeat finding."),
        ("h1", "17. Appendix G \u2014 Audit programme"),
        ("table", {
            "headers": ["Workstream", "Procedures performed", "Days", "Output"],
            "rows": [
                ["Planning and risk assessment", "Interviews, walkthroughs, review of prior reports", "4", "Risk register and test plan"],
                ["Tendering and awards", "File review for 6 contracts; recomputation of thresholds", "5", "C-01, C-02, C-03"],
                ["Contract management", "Register testing (12 records); review dates and signed copies", "3", "C-04, F-07"],
                ["Purchase to pay", "25 purchase orders end to end; three-way match testing", "6", "C-05, C-06, F-03"],
                ["Master data and payments", "Vendor master review; duplicate payment analysis", "4", "C-07, F-06"],
                ["Rebates and credits", "Recalculation of the Tarnwell rebate; supplier statement agreement", "3", "C-08, F-02"],
                ["Third-party risk", "Modern slavery and sanctions evidence for 20 suppliers", "2", "C-09, F-05"],
                ["Inventory interface", "Cycle count results; stock transfer testing", "3", "F-08"],
                ["Reporting", "Drafting, clearance and management responses", "4", "This report"],
            ],
            "widths": [24, 50, 10, 16],
            "align": ["LEFT", "LEFT", "RIGHT", "LEFT"],
        }),
        ("p", "17.1 Total audit effort was 34 days, against a plan of 32 days. The overrun arose from the "
                "additional work required to reconcile the rebate following the variation deed."),
        ("p", "17.2 The audit programme was approved by the Audit Committee on 7 May 2026. Any change to scope "
                "requires the approval of the Chair of the Audit Committee."),
    ],
}
