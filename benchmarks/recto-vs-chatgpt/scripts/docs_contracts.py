"""Supplier agreement documents: original PDF and the 2026 variation deed (DOCX)."""

from __future__ import annotations

import facts as F


ORIGINAL = {
    "filename": "Supplier_Agreement_Original_2023.pdf",
    "kind": "pdf",
    "title": "Framework Supply Agreement \u2014 Tarnwell Polymers Ltd",
    "blocks": [
        ("cover", {
            "company": "Kestrelvale Manufacturing Ltd",
            "doc_type": "Framework Supply Agreement",
            "year": "Dated 1 March 2023",
            "meta": [
                ("Supplier", "Tarnwell Polymers Ltd"),
                ("Supplier number", "SUP-00418"),
                ("Agreement reference", "KML-TP-2023-01"),
                ("Term", "1 March 2023 to 28 February 2028"),
                ("Governing law", "England and Wales"),
            ],
            "footnote": "Private and confidential. This agreement is governed by the laws of England and Wales.",
        }),
        ("pagebreak",),
        ("h1", "Parties and recitals"),
        ("p", "THIS AGREEMENT is made on 1 March 2023 between:"),
        ("p", "(1) KESTRELVALE MANUFACTURING LTD, a company incorporated in England and Wales with company "
              "number 08841267 and whose registered office is at Unit 7, Brightside Industrial Estate, "
              "Sheffield S9 2LR (the \u201cCustomer\u201d); and"),
        ("p", "(2) TARNWELL POLYMERS LTD, a company incorporated in England and Wales with company number "
              "04412890 and whose registered office is at Dinnington Works, Rotherham S25 3QZ (the "
              "\u201cSupplier\u201d)."),
        ("p", "The Customer manufactures precision fluid-handling components and wishes to purchase polymer "
              "seals and valve bodies from the Supplier. The Supplier has represented that it has the "
              "capability, capacity, certifications and experience to supply those products. The parties have "
              "agreed the terms set out below."),
        ("h1", "1. Definitions and interpretation"),
        ("cl", "1.1", "In this Agreement: \u201cAffiliate\u201d means any entity controlling, controlled by or under "
                       "common control with a party; \u201cBusiness Day\u201d means a day other than a Saturday, Sunday or "
                       "public holiday in England; \u201cCharges\u201d means the amounts payable for Products as set out in "
                       "Schedule 2; \u201cContract Year\u201d means each period of twelve months commencing on 1 March; "
                       "\u201cProducts\u201d means the items listed in Schedule 1; \u201cSpecification\u201d means the drawings, "
                       "tolerances and material requirements agreed in writing for a Product."),
        ("cl", "1.2", "A reference to a statute includes any subordinate legislation made under it and any "
                       "amendment or re-enactment. A reference to a clause or schedule is a reference to a clause "
                       "of, or schedule to, this Agreement."),
        ("cl", "1.3", "The headings in this Agreement do not affect its interpretation. Words in the singular "
                       "include the plural and vice versa."),
        ("h1", "2. Appointment and scope"),
        ("cl", "2.1", "The Customer appoints the Supplier as a non-exclusive supplier of the Products for the "
                       "Term, and the Supplier accepts that appointment on the terms of this Agreement."),
        ("cl", "2.2", "Nothing in this Agreement obliges the Customer to purchase any minimum quantity of "
                       "Products, except as expressly set out in a purchase order accepted by the Supplier."),
        ("cl", "2.3", "The Supplier shall not subcontract the manufacture of any Product without the prior "
                       "written consent of the Customer, which shall not be unreasonably withheld."),
        ("h1", "3. Term"),
        ("cl", "3.1", "This Agreement commences on 1 March 2023 and, unless terminated earlier in accordance "
                       "with clause 12, continues until 28 February 2028."),
        ("cl", "3.2", "The parties shall meet not later than six months before the expiry of the Term to discuss "
                       "renewal in good faith. Neither party is obliged to agree a renewal."),
        ("h1", "4. Supply obligations and forecasts"),
        ("cl", "4.1", "The Supplier shall supply the Products in accordance with purchase orders accepted by it "
                       "and with the Specification."),
        ("cl", "4.2", "The Customer shall provide a rolling twelve-month forecast, of which the first three months "
                       "are firm. A forecast is not a purchase order and does not create a binding obligation to "
                       "purchase."),
        ("cl", "4.3", "The Supplier shall maintain capacity sufficient to meet the firm forecast plus twenty per "
                       "cent, and shall notify the Customer within five Business Days if it expects to be unable "
                       "to meet any accepted order."),
        ("cl", "4.4", "Where the Supplier fails to deliver against an accepted purchase order, the Customer may "
                       "purchase substitute goods from a third party and recover the reasonable additional cost "
                       "from the Supplier, subject to clause 11."),
        ("h1", "5. Charges, invoicing and payment"),
        ("cl", "5.1", "The Charges for each Product are set out in Schedule 2 and are exclusive of value added "
                       "tax, which shall be added where applicable."),
        ("cl", "5.2", "The Supplier shall invoice the Customer monthly in arrears for Products delivered in the "
                       "preceding month, quoting the relevant purchase order number."),
        ("cl", "5.3", "The Customer shall pay each undisputed invoice within 60 days of the date of a valid "
                       "invoice."),
        ("cl", "5.4", "The Charges may be adjusted once in each Contract Year by written agreement, by no more "
                       "than the percentage change in the Retail Prices Index over the preceding twelve months, "
                       "subject to a cap of 4 per cent in any Contract Year. Any adjustment takes effect on "
                       "1 March."),
        ("cl", "5.5", "The Customer may set off any amount owed to it by the Supplier under this Agreement "
                       "against any amount payable by the Customer."),
        ("h1", "6. Delivery, risk and title"),
        ("cl", "6.1", "Time of delivery is of the essence for all Products."),
        ("cl", "6.2", "Products shall be delivered DAP Leeds (Incoterms 2020) to the Customer's distribution "
                       "centre at Leeds, or to such other address as the Customer notifies in writing."),
        ("cl", "6.3", "Risk in the Products passes to the Customer on delivery. Title passes on the later of "
                       "delivery and payment in full."),
        ("cl", "6.4", "Each delivery shall be accompanied by a certificate of conformity referencing the batch "
                       "number and the applicable Specification revision."),
        ("cl", "6.5", "The Supplier shall package the Products to withstand normal handling and storage for not "
                       "less than twelve months, and shall mark each package with the Product code, batch "
                       "number and quantity."),
        ("h1", "7. Quality, warranties and remedies"),
        ("cl", "7.1", "The Supplier warrants that each Product shall conform to the Specification, be free from "
                       "defects in design, material and workmanship, and comply with all applicable law, "
                       "including Regulation (EU) 2017/745 where relevant and the Pressure Equipment "
                       "(Safety) Regulations 2016."),
        ("cl", "7.2", "The warranty period is 24 months from delivery, or such longer period as is standard for "
                       "the relevant Product line."),
        ("cl", "7.3", "The Supplier shall maintain a quality management system certified to ISO 9001:2015 and "
                       "shall permit the Customer to audit that system on ten Business Days' notice, not more "
                       "than twice in any twelve-month period."),
        ("cl", "7.4", "If a Product fails to conform, the Customer may require repair, replacement or a credit "
                       "of the Charges, and may recover the reasonable costs of containment, sorting and "
                       "return, subject to clause 11."),
        ("cl", "7.5", "The Supplier shall notify the Customer within 24 hours of becoming aware of any actual or "
                       "suspected product safety issue affecting Products supplied under this Agreement."),
        ("h1", "8. Volume rebate"),
        ("cl", "8.1", "The Supplier shall maintain records of the Charges invoiced in each Contract Year and "
                       "shall provide a statement of those Charges within 30 days of the end of each Contract "
                       "Year."),
        ("cl", "8.2", "Where the aggregate Charges invoiced in a Contract Year exceed \u00a312,000,000, the "
                       "Supplier shall pay to the Customer a rebate equal to 0.5 per cent of the Charges "
                       "invoiced in that Contract Year. The rebate is payable within 60 days of the end of the "
                       "Contract Year."),
        ("cl", "8.3", "The rebate is calculated on invoiced value excluding value added tax, credit notes and "
                       "amounts relating to freight."),
        ("h1", "9. Insurance"),
        ("cl", "9.1", "The Supplier shall maintain product liability and public liability insurance of not less "
                       "than \u00a35,000,000 per occurrence and shall provide evidence of cover on request."),
        ("h1", "10. Intellectual property and tooling"),
        ("cl", "10.1", "All intellectual property in the Specification and in tooling paid for by the Customer "
                       "belongs to the Customer."),
        ("cl", "10.2", "The Supplier holds customer-owned tooling at its premises at the Customer's risk and "
                       "shall return it within 30 days of a written request."),
        ("h1", "11. Liability"),
        ("cl", "11.1", "Nothing in this Agreement excludes or limits either party's liability for death or "
                       "personal injury caused by negligence, fraud or fraudulent misrepresentation, or any "
                       "other liability that cannot lawfully be limited."),
        ("cl", "11.2", "Subject to clause 11.1, the Supplier's total aggregate liability arising under or in "
                       "connection with this Agreement, whether in contract, tort (including negligence) or "
                       "otherwise, shall not exceed \u00a3250,000 (two hundred and fifty thousand pounds)."),
        ("cl", "11.3", "Subject to clause 11.1, neither party is liable for loss of profit, loss of revenue, loss "
                       "of anticipated savings, loss of business or any indirect or consequential loss."),
        ("cl", "11.4", "The Customer's total aggregate liability for unpaid Charges is limited to the amount of "
                       "those Charges."),
        ("h1", "12. Termination"),
        ("cl", "12.1", "Either party may terminate this Agreement immediately by written notice if the other "
                       "commits a material breach that is not remedied within 30 days of notice, or becomes "
                       "insolvent."),
        ("cl", "12.2", "The Customer may terminate this Agreement immediately if the Supplier undergoes a change "
                       "of control to a competitor of the Customer."),
        ("cl", "12.3", "Either party may terminate this Agreement for convenience by giving not less than 90 "
                       "days' written notice to the other party. No termination fee is payable."),
        ("cl", "12.4", "On termination the Supplier shall deliver all customer-owned tooling and all "
                       "documentation relating to the Products, and shall continue to supply spare parts for "
                       "24 months where the Customer so requests."),
        ("h1", "13. Force majeure"),
        ("cl", "13.1", "Neither party is liable for failure to perform caused by an event beyond its reasonable "
                       "control, provided it notifies the other within five Business Days and uses reasonable "
                       "endeavours to mitigate."),
        ("cl", "13.2", "If a force majeure event continues for more than 60 days, either party may terminate "
                       "this Agreement on written notice."),
        ("h1", "14. Anti-bribery, modern slavery and compliance"),
        ("cl", "14.1", "The Supplier shall comply with the Bribery Act 2010 and shall not offer or accept any "
                       "financial or other advantage in connection with this Agreement."),
        ("cl", "14.2", "The Supplier shall publish an annual slavery and human trafficking statement where "
                       "required by section 54 of the Modern Slavery Act 2015, and shall confirm its status in "
                       "writing on request."),
        ("cl", "14.3", "The Supplier shall comply with all applicable export control and sanctions law and shall "
                       "not supply Products for prohibited end uses."),
        ("h1", "15. Confidentiality"),
        ("cl", "15.1", "Each party shall keep confidential all information disclosed by the other that is marked "
                       "confidential or would reasonably be understood to be confidential, and shall use it "
                       "only for the purposes of this Agreement."),
        ("cl", "15.2", "The restrictions in clause 15.1 do not apply to information that is public, "
                       "independently developed or required to be disclosed by law."),
        ("h1", "16. Data protection"),
        ("cl", "16.1", "Where the Supplier processes personal data on behalf of the Customer it shall do so only "
                       "on documented instructions and in accordance with the UK GDPR."),
        ("h1", "17. Assignment and subcontracting"),
        ("cl", "17.1", "Neither party may assign this Agreement without the other's written consent, except to "
                       "an Affiliate on notice."),
        ("h1", "18. Notices"),
        ("cl", "18.1", "Notices shall be in writing and delivered by hand, recorded post or email to the "
                       "addresses set out above, and are deemed received on delivery or, for email, on the next "
                       "Business Day if sent before 17:00."),
        ("h1", "19. Governing law and disputes"),
        ("cl", "19.1", "This Agreement and any dispute arising out of or in connection with it are governed by "
                       "the laws of England and Wales."),
        ("cl", "19.2", "The parties submit to the exclusive jurisdiction of the courts of England and Wales."),
        ("cl", "19.3", "Before commencing proceedings, the parties shall attempt in good faith to resolve any "
                       "dispute through escalation to their respective chief executives within 20 Business "
                       "Days."),
        ("pagebreak",),
        ("h1", "Schedule 1 \u2014 Products"),
        ("table", {
            "headers": ["Product code", "Description", "Material", "Nominal bore"],
            "rows": [
                ["TAR-SEAL-220-25", "PS-220 seal kit, 25 mm", "FKM", "25 mm"],
                ["TAR-SEAL-220-40", "PS-220 seal kit, 40 mm", "FKM", "40 mm"],
                ["TAR-SEAL-310-40", "PS-310 cartridge seal, 40 mm", "FFKM", "40 mm"],
                ["TAR-BODY-440-40", "KV-440 valve body casting, 40 mm", "AISI 316L", "40 mm"],
                ["TAR-BODY-440-50", "KV-440 valve body casting, 50 mm", "AISI 316L", "50 mm"],
                ["TAR-ORING-METRIC", "O-ring set, metric range", "FKM", "various"],
            ],
            "widths": [30, 44, 20, 20],
            "align": ["LEFT", "LEFT", "LEFT", "RIGHT"],
        }),
        ("h1", "Schedule 2 \u2014 Charges"),
        ("p", "Charges are stated per unit in pounds sterling, exclusive of value added tax, at the date of this "
              "Agreement. Quantities are as ordered."),
        ("table", {
            "headers": ["Product code", "Unit", "Charge (\u00a3)", "Annual volume (indicative)"],
            "rows": [
                ["TAR-SEAL-220-25", "each", "18.40", "96,000"],
                ["TAR-SEAL-220-40", "each", "24.75", "74,000"],
                ["TAR-SEAL-310-40", "each", "61.20", "21,000"],
                ["TAR-BODY-440-40", "each", "42.80", "38,000"],
                ["TAR-BODY-440-50", "each", "56.90", "17,000"],
                ["TAR-ORING-METRIC", "set", "6.35", "120,000"],
            ],
            "widths": [32, 14, 24, 30],
            "align": ["LEFT", "LEFT", "RIGHT", "RIGHT"],
        }),
        ("h1", "Schedule 3 \u2014 Quality and delivery metrics"),
        ("cl", "1", "On-time delivery shall be measured as the percentage of order lines delivered in full on or "
                     "before the confirmed delivery date, calculated monthly and rolling quarterly."),
        ("cl", "2", "The target on-time delivery rate is 96 per cent. The quality target is not more than 250 "
                     "defective parts per million."),
        ("cl", "3", "The Supplier shall submit a corrective action plan within ten Business Days of a written "
                     "request following any month in which either target is missed."),
        ("cl", "4", "Where on-time delivery in a calendar quarter is below 95 per cent, the Supplier shall credit "
                     "the Customer with 1.5 per cent of the Charges invoiced in that quarter. Where it is below "
                     "90 per cent, the credit is 3.0 per cent."),
        ("cl", "5", "Service credits are the Customer's sole financial remedy for late delivery and are without "
                     "prejudice to the Customer's right to terminate for persistent failure."),
        ("h1", "Schedule 4 \u2014 Rebate calculation"),
        ("cl", "1", "The rebate is calculated on the aggregate Charges invoiced in the Contract Year, excluding "
                     "value added tax, credit notes and freight."),
        ("cl", "2", "The Supplier shall provide a statement within 30 days of the Contract Year end. The Customer "
                     "may audit the statement on reasonable notice."),
        ("pagebreak",),
        ("h1", "Schedule 5 \u2014 Reporting and business review"),
        ("cl", "1", "The Supplier shall provide a monthly report within five Business Days of month end "
                     "covering: order book and confirmed delivery dates; on-time delivery in full; defective "
                     "parts per million; open corrective actions; and any anticipated capacity constraint "
                     "in the following three months."),
        ("cl", "2", "The Supplier shall attend a quarterly business review with the Customer's procurement "
                     "and quality functions. The agenda shall include performance against Schedule 3, "
                     "continuous improvement initiatives and a forward capacity plan."),
        ("cl", "3", "The Supplier shall notify the Customer within two Business Days of any change to its "
                     "senior management team, its certification status or its ownership."),
        ("cl", "4", "The Supplier shall provide an annual certificate of insurance and an annual "
                     "confirmation of compliance with clause 14."),
        ("table", {
            "caption": "Reporting calendar",
            "headers": ["Report", "Frequency", "Due", "Recipient"],
            "rows": [
                ["Delivery and quality scorecard", "Monthly", "5 Business Days after month end", "Procurement"],
                ["Open corrective actions", "Monthly", "5 Business Days after month end", "Quality"],
                ["Capacity plan", "Quarterly", "Before the quarterly review", "Procurement"],
                ["Certificate of insurance", "Annual", "31 January", "Legal"],
                ["Modern slavery confirmation", "Annual", "31 March", "Compliance"],
            ],
            "widths": [38, 16, 28, 18],
            "align": ["LEFT", "LEFT", "LEFT", "LEFT"],
        }),
        ("h1", "Schedule 6 \u2014 Change control"),
        ("cl", "1", "No change to a Specification, a Product, a manufacturing process or a subcontractor may be "
                     "implemented without a written change request accepted by the Customer."),
        ("cl", "2", "A change request shall state the reason for the change, the affected part numbers, the "
                     "effect on form, fit or function, the effect on price and lead time, and the proposed "
                     "implementation date."),
        ("cl", "3", "The Customer shall respond to a change request within ten Business Days. A change that "
                     "affects a pressure-containing component requires re-testing in accordance with "
                     "Schedule 3 before implementation."),
        ("cl", "4", "The Supplier shall maintain a change log and make it available to the Customer on request."),
        ("table", {
            "caption": "Change classification",
            "headers": ["Class", "Description", "Customer approval", "Re-qualification"],
            "rows": [
                ["1", "Documentation only", "Notice", "None"],
                ["2", "Process or tooling change", "Written approval", "Dimensional inspection"],
                ["3", "Material or seal compound change", "Written approval", "Full type test"],
                ["4", "Manufacturing site change", "Written approval", "Full type test and audit"],
            ],
            "widths": [10, 34, 28, 28],
            "align": ["LEFT", "LEFT", "LEFT", "LEFT"],
        }),
        ("h1", "Schedule 7 \u2014 Approved subcontractors"),
        ("p", "The following subcontractors are approved as at the date of this Agreement. Any addition or "
              "replacement requires the Customer's prior written consent under clause 2.3."),
        ("table", {
            "headers": ["Subcontractor", "Process", "Location", "Approval date"],
            "rows": [
                ["Corrin Castings Ltd", "Valve body casting", "Sheffield", "1 March 2023"],
                ["Vale Surface Treatment Ltd", "Passivation", "Rotherham", "1 March 2023"],
                ["Pemberton Testing Services Ltd", "Hydrostatic testing", "Leeds", "1 March 2023"],
            ],
            "widths": [32, 30, 20, 18],
            "align": ["LEFT", "LEFT", "LEFT", "LEFT"],
        }),
        ("pagebreak",),
        ("h1", "Execution"),
        ("p", "Signed for and on behalf of KESTRELVALE MANUFACTURING LTD:"),
        ("p", "Signature: ______________________\nName: Rebecca Thorne\nPosition: Chief Financial Officer\n"
              "Date: 1 March 2023"),
        ("p", "Signed for and on behalf of TARNWELL POLYMERS LTD:"),
        ("p", "Signature: ______________________\nName: Iain Corrigan\nPosition: Managing Director\n"
              "Date: 1 March 2023"),
    ],
}


REVISED = {
    "filename": "Supplier_Agreement_Revised_2026.docx",
    "kind": "docx",
    "title": "Variation Deed \u2014 Tarnwell Polymers Ltd",
    "blocks": [
        ("h1", "VARIATION DEED"),
        ("p", "relating to a Framework Supply Agreement dated 1 March 2023"),
        ("p", "between KESTRELVALE MANUFACTURING LTD and TARNWELL POLYMERS LTD"),
        ("p", "Dated 18 June 2026"),
        ("h1", "Parties"),
        ("p", "(1) KESTRELVALE MANUFACTURING LTD, a company incorporated in England and Wales (company number "
              "08841267) whose registered office is at Unit 7, Brightside Industrial Estate, Sheffield S9 2LR "
              "(the \u201cCustomer\u201d); and"),
        ("p", "(2) TARNWELL POLYMERS LTD, a company incorporated in England and Wales (company number 04412890) "
              "whose registered office is at Dinnington Works, Rotherham S25 3QZ (the \u201cSupplier\u201d)."),
        ("h1", "Recitals"),
        ("p", "(A) The parties entered into a Framework Supply Agreement dated 1 March 2023 (the \u201cOriginal "
              "Agreement\u201d) under which the Supplier supplies polymer seals and valve bodies to the Customer."),
        ("p", "(B) The Original Agreement expires on 28 February 2028. The parties wish to extend its term, to "
              "reduce the Charges for certain Products, to revise the rebate arrangements, to increase the "
              "Supplier's liability cap and to make the other changes set out in this Deed."),
        ("p", "(C) This Deed is entered into pursuant to clause 21 of the Original Agreement, which permits "
              "variation only by a document signed by both parties."),
        ("p", "IT IS AGREED as follows:"),
        ("h1", "1. Definitions and interpretation"),
        ("p", "1.1 In this Deed, unless the context otherwise requires, words and expressions defined in the "
              "Original Agreement have the same meanings when used in this Deed."),
        ("p", "1.2 \u201cEffective Date\u201d means 1 July 2026. \u201cPrice Reduction Date\u201d means 1 August "
              "2026. \u201cRevised Agreement\u201d means the Original Agreement as varied by this Deed."),
        ("p", "1.3 With effect from the Effective Date, the Original Agreement shall be read and construed as "
              "varied by this Deed. Save as expressly varied, the Original Agreement remains in full force and "
              "effect."),
        ("h1", "2. Variation of term"),
        ("p", "2.1 Clause 3.1 of the Original Agreement shall be deleted and replaced with the following:"),
        ("quote", "\u201c3.1 This Agreement commences on 1 March 2023 and, unless terminated earlier in accordance "
                  "with clause 12, continues until 28 February 2031.\u201d"),
        ("p", "2.2 Clause 3.2 shall be amended by replacing \u201csix months\u201d with \u201cnine months\u201d."),
        ("h1", "3. Reduction in Charges"),
        ("p", "3.1 With effect from the Price Reduction Date, the Charges set out in Schedule 2 to the Original "
              "Agreement shall be reduced by 4.0 per cent. The reduced Charges are set out in Annex 2 to this "
              "Deed."),
        ("p", "3.2 The reduction applies to all Products listed in Schedule 1 and to any Product added to "
              "Schedule 1 after the date of this Deed, unless the parties expressly agree otherwise in "
              "writing."),
        ("p", "3.3 The reduction is not retrospective. Charges invoiced before the Price Reduction Date remain "
              "payable in full, and no credit note shall be issued in respect of Products delivered before that "
              "date."),
        ("p", "3.4 For the avoidance of doubt, the reduction is applied to the Charges in force immediately "
              "before the Price Reduction Date and not to any earlier list price."),
        ("h1", "4. Rebate"),
        ("p", "4.1 Clause 8.2 of the Original Agreement and Schedule 4 are deleted and replaced with the "
              "provisions set out in Schedule A to this Deed."),
        ("p", "4.2 The revised rebate applies to the Contract Year commencing 1 March 2026 and to each subsequent "
              "Contract Year. No rebate is payable in respect of the Contract Year ended 28 February 2026 other "
              "than under the terms of the Original Agreement."),
        ("h1", "5. Liability"),
        ("p", "5.1 Clause 11.2 of the Original Agreement shall be deleted and replaced with the following:"),
        ("quote", "\u201c11.2 Subject to clause 11.1, the Supplier's total aggregate liability arising under or in "
                  "connection with this Agreement, whether in contract, tort (including negligence) or "
                  "otherwise, shall not exceed \u00a3750,000 (seven hundred and fifty thousand pounds).\u201d"),
        ("p", "5.2 Clause 11.1 and clause 11.3 are unchanged. The increase in the cap applies to acts and "
              "omissions occurring on or after the Effective Date."),
        ("p", "5.3 The parties acknowledge that the increase in the liability cap reflects the Customer's "
              "assessment of the criticality of the Products to its pressure equipment obligations."),
        ("h1", "6. Termination"),
        ("p", "6.1 Clause 12.3 of the Original Agreement shall be deleted and replaced with the following:"),
        ("quote", "\u201c12.3 Either party may terminate this Agreement for convenience by giving not less than 180 "
                  "days' written notice to the other party. Where the Customer terminates under this clause "
                  "12.3, the Customer shall pay an early termination fee equal to six months' average monthly "
                  "Charges calculated over the twelve months preceding the date of the notice.\u201d"),
        ("p", "6.2 A termination notice given before the Effective Date shall be construed in accordance with the "
              "Original Agreement."),
        ("p", "6.3 Clause 12.4 remains in force, save that the spare parts period is extended from 24 months to "
              "36 months."),
        ("h1", "7. Delivery, payment and indexation"),
        ("p", "7.1 Clause 6.2 shall be deleted and replaced with: \u201cProducts shall be delivered DDP "
              "Kestrelvale Leeds (Incoterms 2020) to the Customer's distribution centre at Leeds.\u201d"),
        ("p", "7.2 Clause 5.3 shall be amended by replacing \u201c60 days\u201d with \u201c45 days\u201d."),
        ("p", "7.3 Clause 5.4 shall be deleted and replaced with the following: \u201cThe Charges may be adjusted "
              "once in each Contract Year by written agreement, by no more than the percentage change in the "
              "Consumer Prices Index over the preceding twelve months, subject to a cap of 3 per cent in any "
              "Contract Year. Any adjustment takes effect on 1 January, the first such review being 1 January "
              "2027. Where the percentage change is less than 1 per cent, no adjustment shall be made.\u201d"),
        ("h1", "8. Compliance audit rights"),
        ("p", "8.1 A new clause 14.5 shall be inserted as follows:"),
        ("quote", "\u201c14.5 The Supplier shall permit the Customer, on not less than 30 days' written notice and "
                  "not more than once in any twelve-month period, to audit the Supplier's compliance with "
                  "clauses 14.1 to 14.3, including access to relevant records and to personnel responsible for "
                  "compliance. The Supplier shall implement any remediation plan agreed following such an audit "
                  "within 60 days.\u201d"),
        ("p", "8.2 The audit right in clause 7.3 (quality management system) is unaffected and remains limited to "
              "two audits in any twelve-month period."),
        ("h1", "9. Insurance"),
        ("p", "9.1 Clause 9.1 shall be amended by replacing \u00a35,000,000 with \u00a310,000,000."),
        ("h1", "10. Data protection and confidentiality"),
        ("p", "10.1 Clause 16.1 of the Original Agreement is amended so that the Supplier shall notify the "
              "Customer without undue delay, and in any event within 24 hours, of becoming aware of a personal "
              "data breach affecting Customer data."),
        ("p", "10.2 Clause 15.1 is amended to extend the confidentiality obligation to the Supplier's "
              "subcontractors and to survive termination for a period of five years."),
        ("p", "10.3 The Supplier may refer to the Customer as a customer in general marketing material but may "
              "not use the Customer's name in a press release or case study without prior written consent."),
        ("h1", "11. Notices"),
        ("p", "11.1 Clause 18.1 is amended so that notices relating to a breach, a termination or a dispute "
              "must be sent by recorded post and by email, and are effective only when both have been sent."),
        ("p", "11.2 The Supplier's notice address is updated to Dinnington Works, Rotherham S25 3QZ, marked for "
              "the attention of the Managing Director."),
        ("h1", "12. Relationship management and transition"),
        ("p", "12.1 Each party shall appoint a relationship manager with authority to resolve operational issues. "
              "The Customer's relationship manager is the Head of Procurement, and the Supplier's is its "
              "Commercial Director."),
        ("p", "12.2 The parties shall meet quarterly. The agenda shall include performance against Schedule 3, "
              "the rebate position, the forward capacity plan and any change requests."),
        ("p", "12.3 On expiry or termination, the Supplier shall cooperate for 90 days to transfer tooling, "
              "specifications, test records and any regulatory approvals to the Customer or a replacement "
              "supplier. This obligation is in addition to clause 12.4 as amended."),
        ("p", "12.4 The Supplier shall maintain a business continuity plan covering the loss of its principal "
              "manufacturing site and shall provide a summary to the Customer on request."),
        ("h1", "13. General"),
        ("p", "13.1 This Deed is the entire agreement between the parties in respect of its subject matter and "
              "supersedes all prior negotiations, representations and understandings relating to it."),
        ("p", "13.2 No variation of this Deed is effective unless made in writing and signed by both parties."),
        ("p", "13.3 This Deed is governed by the laws of England and Wales, and the parties submit to the "
              "exclusive jurisdiction of the courts of England and Wales."),
        ("p", "13.4 This Deed may be executed in counterparts, each of which is an original and all of which "
              "together constitute one instrument."),
        ("h1", "Schedule A \u2014 Restated clause 8.2 and rebate table"),
        ("p", "\u201c8.2 Where the aggregate Charges invoiced in a Contract Year equal or exceed "
              "\u00a315,000,000, the Supplier shall pay to the Customer a rebate calculated in accordance with "
              "the table below on the Charges invoiced in that Contract Year. The rebate is payable within 60 "
              "days of the end of the Contract Year.\u201d"),
        ("table", {
            "headers": ["Annual invoiced value", "Rebate rate"],
            "rows": [
                ["At least \u00a315,000,000 but less than \u00a320,000,000", "1.0 per cent"],
                ["At least \u00a320,000,000 but less than \u00a325,000,000", "1.5 per cent"],
                ["\u00a325,000,000 or more", "2.0 per cent"],
            ],
            "widths": [70, 30],
            "align": ["LEFT", "RIGHT"],
        }),
        ("p", "The rebate is calculated on invoiced value excluding value added tax, credit notes and freight, "
              "and applies to the whole of the invoiced value in the Contract Year, not only to the portion "
              "above the threshold."),
        ("h1", "Annex 1 \u2014 Compliance audit protocol"),
        ("p", "1. The Customer shall give at least 30 days' written notice specifying the scope of the audit and "
              "the records required."),
        ("p", "2. The audit shall be conducted during normal business hours and shall not unreasonably interfere "
              "with the Supplier's operations."),
        ("p", "3. The Supplier may redact information that is legally privileged or unrelated to the scope."),
        ("p", "4. Findings shall be recorded in a written report within 20 Business Days of the closing meeting."),
        ("p", "5. The Supplier shall provide a remediation plan within 30 days of the report and shall complete "
              "agreed actions within 60 days."),
        ("h1", "Annex 2 \u2014 Illustration of the price adjustment"),
        ("p", "The following table illustrates the effect of clause 3.1 on the principal Products. Figures are "
              "per unit in pounds sterling and are provided for illustration only; the Charges in force are "
              "those derived by applying the 4.0 per cent reduction to Schedule 2."),
        ("table", {
            "headers": ["Product code", "Charge before 1 Aug 2026", "Reduction", "Charge from 1 Aug 2026"],
            "rows": [
                ["TAR-SEAL-220-25", "19.06", "4.0%", "18.30"],
                ["TAR-SEAL-220-40", "25.64", "4.0%", "24.61"],
                ["TAR-SEAL-310-40", "63.40", "4.0%", "60.87"],
                ["TAR-BODY-440-40", "44.34", "4.0%", "42.57"],
                ["TAR-BODY-440-50", "58.95", "4.0%", "56.59"],
                ["TAR-ORING-METRIC", "6.58", "4.0%", "6.32"],
            ],
            "widths": [32, 24, 16, 24],
            "align": ["LEFT", "RIGHT", "RIGHT", "RIGHT"],
        }),
        ("p", "Charges before 1 August 2026 reflect the indexation of 3.6 per cent applied on 1 March 2026. No "
              "indexation was applied on 1 March 2025 because the movement in the Retail Prices Index was below "
              "the 1.5 per cent threshold then in force."),
        ("h1", "Schedule B \u2014 Products added to Schedule 1"),
        ("p", "With effect from the Price Reduction Date, the following Products are added to Schedule 1 to "
              "the Original Agreement. The Charges for these Products are derived by applying the 4.0 per "
              "cent reduction to the agreed launch price."),
        ("table", {
            "headers": ["Product code", "Description", "Material", "Charge (\u00a3)"],
            "rows": [
                ["TAR-BODY-440X-40", "KV-440X valve body casting, 40 mm", "AISI 316L annealed", "58.30"],
                ["TAR-BODY-440X-50", "KV-440X valve body casting, 50 mm", "AISI 316L annealed", "74.15"],
                ["TAR-SEAL-310-50", "PS-310 cartridge seal, 50 mm", "FFKM", "84.60"],
                ["TAR-SEAT-440X", "PEEK seat, 40 mm and 50 mm", "PEEK", "9.85"],
            ],
            "widths": [26, 44, 18, 12],
            "align": ["LEFT", "LEFT", "LEFT", "RIGHT"],
        }),
        ("p", "B.1 The addition of these Products does not change the approved subcontractor list in Schedule 7. "
              "Any new subcontractor requires the Customer's prior written consent."),
        ("h1", "Schedule C \u2014 Restated Schedule 3 (service credits and quality)"),
        ("p", "Schedule 3 to the Original Agreement is restated as follows, with effect from the Effective "
              "Date. The measurement method is unchanged."),
        ("table", {
            "headers": ["Measure", "Threshold", "Service credit", "Cap"],
            "rows": [
                ["On-time delivery in a calendar quarter", "95% or above", "None", "n/a"],
                ["On-time delivery in a calendar quarter", "90% to 95%", "1.5% of quarterly Charges", "5% of annual Charges"],
                ["On-time delivery in a calendar quarter", "Below 90%", "3.0% of quarterly Charges", "5% of annual Charges"],
                ["Defective parts per million", "Above 250", "Corrective action plan within 10 Business Days", "n/a"],
                ["Repeat quality failure", "Two consecutive quarters above 250 PPM", "Customer may require third-party sorting at Supplier cost", "n/a"],
            ],
            "widths": [34, 22, 28, 16],
            "align": ["LEFT", "LEFT", "LEFT", "LEFT"],
        }),
        ("p", "Service credits are calculated on Charges invoiced in the relevant quarter and are applied as a "
              "credit note in the following quarter. They are the Customer's sole financial remedy for late "
              "delivery, without prejudice to termination rights for persistent failure."),
        ("h1", "Annex 3 \u2014 Transition obligations"),
        ("p", "1. Within 30 days of a request, the Supplier shall provide a complete list of tooling, fixtures "
              "and gauges held on the Customer's behalf, with location and condition."),
        ("p", "2. Within 60 days of a request, the Supplier shall provide the current process parameters, "
              "control plans and inspection records for each part number."),
        ("p", "3. The Supplier shall make its technical staff available for knowledge transfer for up to 10 "
              "Business Days, at the Supplier's cost where the request follows a termination for cause."),
        ("p", "4. Any tooling returned shall be cleaned, preserved and packed for transport in accordance with "
              "the Supplier's standard preservation procedure."),
        ("p", "5. The Supplier shall continue to supply spare parts for 36 months after termination, in "
              "accordance with clause 12.4 as amended by this Deed."),
        ("h1", "Execution"),
        ("p", "Executed as a deed on 18 June 2026."),
        ("p", "Signed for and on behalf of KESTRELVALE MANUFACTURING LTD\nName: Rebecca Thorne\n"
              "Position: Chief Financial Officer"),
        ("p", "Signed for and on behalf of TARNWELL POLYMERS LTD\nName: Iain Corrigan\n"
              "Position: Managing Director"),
        ("p", "Witnessed by: Helen Marsh, Company Secretary, Kestrelvale Manufacturing Ltd"),
    ],
}
