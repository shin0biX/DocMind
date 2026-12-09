"""Technical specification, board minutes and quarterly business review."""

from __future__ import annotations

import facts as F

P = F.PEOPLE
V = F.VALVE

SPEC = {
    "filename": "Product_Technical_Specifications.pdf",
    "kind": "pdf",
    "title": "KV-440 and KV-440X Valve Series \u2014 Technical Specification",
    "blocks": [
        ("cover", {
            "company": "Kestrelvale Manufacturing Ltd",
            "doc_type": "Technical Specification",
            "year": f"KV-440 / KV-440X \u00b7 Document TS-440 \u00b7 {V['revision']} \u00b7 {V['revision_date']}",
            "meta": [
                ("Applies to", "KV-440 and KV-440X valve bodies and assemblies"),
                ("Supersedes", "Rev B (4 March 2024)"),
                ("Prepared by", "Engineering, Sheffield"),
                ("Approved by", "D. Okafor, Chief Executive Officer"),
                ("Classification", "Customer-available"),
            ],
            "footnote": "This specification is controlled. Confirm the current revision before ordering or "
                        "installing.",
        }),
        ("pagebreak",),
        ("h1", "1. Scope"),
        ("p", "1.1 This specification defines the design, materials, performance, testing and marking "
              "requirements for the KV-440 and KV-440X valve series. It applies to valve bodies supplied as "
              "castings or as fully assembled valves with actuators."),
        ("p", "1.2 The KV-440X is a higher-pressure variant of the KV-440 platform. It shares the face-to-face "
              "dimensions and port centres of the KV-440 but differs in body material condition, seal "
              "compound and pressure class. Interchangeability is limited to the mounting interface; internal "
              "components are not interchangeable."),
        ("p", "1.3 This specification does not cover actuation control logic, which is defined in TS-441, or "
              "the coating systems applied to external surfaces, which are defined in TS-310."),
        ("h1", "2. Normative references"),
        ("table", {
            "headers": ["Reference", "Title"],
            "rows": [
                ["EN 12516-1", "Industrial valves \u2014 Shell design strength \u2014 Tabulation method"],
                ["EN 12266-1", "Industrial valves \u2014 Testing of metallic valves \u2014 Pressure tests"],
                ["ISO 5208", "Industrial valves \u2014 Pressure testing of metallic valves"],
                ["PED 2014/68/EU", "Pressure Equipment Directive"],
                ["EN 10204", "Metallic products \u2014 Types of inspection documents"],
                ["ISO 9001:2015", "Quality management systems"],
                ["IEC 61508", "Functional safety of electrical/electronic safety-related systems"],
            ],
            "widths": [24, 76],
            "align": ["LEFT", "LEFT"],
        }),
        ("h1", "3. Product family"),
        ("table", {
            "headers": ["Model", "Nominal bore", "Connection", "Pressure class", "Seal"],
            "rows": [
                ["KV-440-25", "25 mm", "BSPP female", "PN25", "FKM"],
                ["KV-440-32", "32 mm", "BSPP female", "PN25", "FKM"],
                ["KV-440-40", "40 mm", "BSPP female", "PN25", "FKM"],
                ["KV-440-50", "50 mm", "Flanged EN 1092-1", "PN25", "FKM"],
                ["KV-440X-40", "40 mm", "BSPP female", "PN40", "FFKM"],
                ["KV-440X-50", "50 mm", "Flanged EN 1092-1", "PN40", "FFKM"],
            ],
            "widths": [20, 18, 30, 16, 16],
            "align": ["LEFT", "RIGHT", "LEFT", "LEFT", "LEFT"],
        }),
        ("p", "The KV-440X was released to series production on 12 September 2026 as revision C of this "
              "specification. Revision B covered the KV-440 only."),
        ("h1", "4. Materials"),
        ("table", {
            "headers": ["Component", "KV-440", "KV-440X"],
            "rows": [
                ["Body and bonnet", "AISI 316L (1.4404)", "AISI 316L (1.4404), solution annealed"],
                ["Stem", "AISI 316 (1.4401)", "AISI 316 (1.4401), rolled thread"],
                ["Seal", V["seal_baseline"], V["seal_revised"]],
                ["Seat", "PTFE", "PEEK"],
                ["Body casting standard", "EN 10213", "EN 10213, with impact test at \u221246 \u00b0C"],
                ["Inspection document", "EN 10204 3.1", "EN 10204 3.1 plus hardness report"],
            ],
            "widths": [26, 37, 37],
            "align": ["LEFT", "LEFT", "LEFT"],
        }),
        ("p", "4.1 Seal materials. FKM seals are suitable for water, mild aqueous solutions and the majority of "
              "industrial oils. FFKM seals are required for steam service above 130 \u00b0C, for aggressive "
              "amine-based coatings solvents and for all KV-440X applications."),
        ("p", "4.2 Seal substitution. Substituting FKM for FFKM, or the reverse, invalidates the pressure rating "
              "and the PED classification. Any substitution requires written approval from Kestrelvale "
              "Engineering and a new declaration of conformity."),
        ("h1", "5. Pressure and temperature ratings"),
        ("p", "5.1 The maximum allowable working pressure (MAWP) is 25 bar for the KV-440 and 40 bar for the "
              "KV-440X at 20 \u00b0C, derated as set out below."),
        ("table", {
            "caption": "Maximum allowable working pressure by temperature (bar)",
            "headers": ["Temperature", "KV-440", "KV-440X"],
            "rows": [
                ["\u221230 \u00b0C", "Not permitted", "40.0"],
                ["\u221220 \u00b0C", "25.0", "40.0"],
                ["20 \u00b0C", "25.0", "40.0"],
                ["80 \u00b0C", "22.4", "38.2"],
                ["120 \u00b0C", "18.6", "34.0"],
                ["150 \u00b0C", "Not permitted", "28.4"],
                ["180 \u00b0C", "Not permitted", "Not permitted"],
            ],
            "widths": [30, 35, 35],
            "align": ["LEFT", "RIGHT", "RIGHT"],
        }),
        ("p", "5.2 The KV-440 is rated for a minimum temperature of \u221220 \u00b0C and a maximum of "
              "120 \u00b0C. The KV-440X is rated for \u221230 \u00b0C to 150 \u00b0C. Operation outside these "
              "ranges is not covered by the declaration of conformity."),
        ("p", "5.3 The burst pressure of both models is at least four times the MAWP at 20 \u00b0C when tested in "
              "accordance with EN 12266-1."),
        ("h1", "6. Performance"),
        ("table", {
            "headers": ["Parameter", "KV-440", "KV-440X"],
            "rows": [
                ["Maximum allowable working pressure", "25 bar", "40 bar"],
                ["Temperature range", "\u221220 to 120 \u00b0C", "\u221230 to 150 \u00b0C"],
                ["Leakage class (ISO 5208)", "Rate A (zero leakage)", "Rate A (zero leakage)"],
                ["Design cycles", "50,000", "100,000"],
                ["Cv at nominal bore 40 mm", "18.4", "19.1"],
                ["Weight, 40 mm body", "2.61 kg", "2.84 kg"],
                ["Bore", "40 mm", "40 mm"],
            ],
            "widths": [44, 28, 28],
            "align": ["LEFT", "RIGHT", "RIGHT"],
        }),
        ("p", "6.1 Design cycles are verified by a type test at 1.5 times MAWP and at the maximum rated "
              "temperature. The KV-440X completed 100,000 cycles during qualification with no measurable seat "
              "degradation."),
        ("h1", "7. Flow characteristics"),
        ("p", "7.1 The table below states the flow coefficient (Cv) at the nominal bore. Values are measured at "
              "20 \u00b0C with water and are stated for the fully open position."),
        ("table", {
            "caption": "Flow coefficient by nominal bore",
            "headers": ["Nominal bore", "KV-440 Cv", "KV-440X Cv", "Pressure drop at 10 m\u00b3/h"],
            "rows": [
                ["25 mm", "7.2", "7.4", "0.42 bar"],
                ["32 mm", "11.6", "11.9", "0.26 bar"],
                ["40 mm", "18.4", "19.1", "0.15 bar"],
                ["50 mm", "29.8", "30.4", "0.08 bar"],
            ],
            "widths": [22, 20, 20, 38],
            "align": ["LEFT", "RIGHT", "RIGHT", "RIGHT"],
        }),
        ("p", "7.2 The KV-440X has a slightly higher Cv than the KV-440 at the same bore because of the revised "
              "seat geometry. The difference is within the measurement tolerance of EN 60534-2-3 and should not "
              "be relied on for sizing purposes."),
        ("p", "7.3 Cavitation. Both models are suitable for liquid service only where the downstream pressure "
              "remains above the vapour pressure of the fluid. Where flashing or cavitation is possible, a "
              "multi-stage trim or a different valve series must be specified."),
        ("h1", "8. Testing and qualification"),
        ("p", "8.1 Every valve is hydrostatically tested at 1.5 times the MAWP for a minimum of 60 seconds. "
              "Shell and seat tests are recorded on the test certificate supplied with each valve."),
        ("p", "8.2 Type testing comprises: shell test, seat leakage test, burst test, cyclic endurance test and, "
              "for the KV-440X, a low-temperature impact test on the body casting."),
        ("p", "8.3 The KV-440 and KV-440X are classified under PED 2014/68/EU as Category II (KV-440) and "
              "Category III (KV-440X) for group 2 gases and liquids. The declaration of conformity is issued "
              "with each shipment."),
        ("h1", "9. Marking and traceability"),
        ("p", "9.1 Each valve is marked with the model, nominal bore, pressure class, heat number, serial "
              "number, manufacturing date and the CE mark."),
        ("p", "9.2 Traceability is maintained from the heat number of the body casting through to the finished "
              "valve. Records are retained for ten years."),
        ("p", "9.3 A 2D data matrix code on the body links to the digital test certificate."),
        ("h1", "10. Installation"),
        ("p", "10.1 Valves may be installed in any orientation, but the preferred orientation is with the stem "
              "vertical or horizontal. The body must not be used as a pipe support."),
        ("p", "10.2 Flanged connections must be tightened in a cross pattern to the torque stated in the "
              "installation instructions. Gaskets are not supplied with BSPP models."),
        ("p", "10.3 The pipeline must be flushed before commissioning. Debris trapped in the seat is the most "
              "common cause of reported leakage in the first month of service."),
        ("h1", "11. Limitations and prohibited service"),
        ("p", "11.1 The KV-440 series is not suitable for chlorine service, for oxygen service, or for "
              "hydrofluoric acid. The KV-900 series must be used for these media."),
        ("p", "11.2 The valves are not fire-rated and must not be used where a fire-safe design is required by "
              "the applicable standard."),
        ("p", "11.3 Steam service above 130 \u00b0C requires the FFKM seal option and is available only on the "
              "KV-440X."),
        ("p", "11.4 The KV-440 baseline remains available for legacy systems and spares. New installations "
              "requiring pressures above 25 bar must specify the KV-440X."),
        ("h1", "12. Commissioning checklist"),
        ("p", "12.1 The following checks must be completed before commissioning. A signed checklist must be "
               "retained by the installing contractor for the life of the installation."),
        ("table", {
            "headers": ["Check", "Requirement"],
            "rows": [
                ["Orientation", "Stem vertical or horizontal; actuator accessible"],
                ["Pipe alignment", "Flanges parallel within 0.5 mm; no imposed strain on body"],
                ["Gaskets", "Correct material for the medium; new gaskets on reassembly"],
                ["Thread sealant", "PTFE tape or anaerobic sealant; no tape into the bore"],
                ["Flushing", "Pipeline flushed before valve is closed for the first time"],
                ["Torque", "Flange bolts tightened in cross pattern to 45 Nm"],
                ["Actuator", "Supply pressure 4 to 8 bar; stroke tested in both directions"],
                ["Documentation", "Test certificate and declaration of conformity filed"],
            ],
            "widths": [24, 76],
            "align": ["LEFT", "LEFT"],
        }),
        ("h1", "13. Maintenance"),
        ("p", "13.1 Seal replacement is recommended at 25,000 cycles or every three years, whichever is sooner. "
              "The KV-440X seal interval is 50,000 cycles or five years."),
        ("p", "13.2 A seal service kit comprises two seals, one seat, one stem packing and the required "
              "lubricant. Kits are ordered using the PS-220 series codes for the KV-440 and PS-310 for the "
              "KV-440X."),
        ("h1", "14. Dimensions and interfaces"),
        ("table", {
            "caption": "Principal dimensions (mm)",
            "headers": ["Model", "Face to face", "Body OD", "Height", "Port thread", "Weight"],
            "rows": [
                ["KV-440-25", "110", "58", "96", "G 1\"", "1.42 kg"],
                ["KV-440-32", "130", "66", "108", "G 1\u00bc\"", "1.86 kg"],
                ["KV-440-40", "150", "74", "118", "G 1\u00bd\"", "2.61 kg"],
                ["KV-440-50", "190", "92", "132", "DN50 flanged", "4.12 kg"],
                ["KV-440X-40", "150", "74", "120", "G 1\u00bd\"", "2.84 kg"],
                ["KV-440X-50", "190", "92", "136", "DN50 flanged", "4.48 kg"],
            ],
            "widths": [20, 18, 14, 14, 22, 12],
            "align": ["LEFT", "RIGHT", "RIGHT", "RIGHT", "LEFT", "RIGHT"],
        }),
        ("p", "14.1 The mounting interface of the KV-440X is identical to that of the KV-440 at the same nominal "
               "bore. Face-to-face dimensions, port centres and flange drilling are unchanged, so a KV-440X "
               "body may be fitted in place of a KV-440 body without pipe modification."),
        ("p", "14.2 The KV-440X bonnet is 2 mm taller than the KV-440 bonnet. Where the installation has a "
               "fixed overhead clearance of less than 125 mm above a 40 mm valve, the assembly should be "
               "checked against the installation drawing before substitution."),
        ("p", "14.3 Flanged models conform to EN 1092-1, type 21, PN40 drilling. Gaskets, bolts and nuts are "
               "not supplied."),
        ("h1", "15. Actuation and accessories"),
        ("p", "15.1 Manual operation is by a 120 mm handwheel with an anti-clockwise opening direction. The "
               "stem accepts a 14 mm square drive for a portable actuator."),
        ("p", "15.2 The AC-40 pneumatic actuator is available for both models and is rated for a supply "
               "pressure of 4 to 8 bar. The actuator is not suitable for safety-instrumented functions above "
               "SIL 1 unless ordered with the redundant seal option and a certified position transmitter."),
        ("table", {
            "caption": "Accessory options",
            "headers": ["Option", "Code suffix", "Compatibility", "Notes"],
            "rows": [
                ["Pneumatic actuator", "-PA", "KV-440, KV-440X", "4 to 8 bar supply; spring return"],
                ["Position transmitter", "-PT", "KV-440X only", "4 to 20 mA, ATEX zone 2"],
                ["Lockable handwheel", "-LH", "Both", "Padlock not supplied"],
                ["Extended stem", "-ES", "Both", "Adds 150 mm; increases weight by 0.4 kg"],
                ["Steam jacket", "-SJ", "KV-440X only", "Required above 150 \u00b0C ambient"],
            ],
            "widths": [26, 16, 24, 34],
            "align": ["LEFT", "LEFT", "LEFT", "LEFT"],
        }),
        ("h1", "16. Ordering, packaging and storage"),
        ("p", "16.1 The ordering code is constructed as model, nominal bore, connection type, seal option and "
               "accessory suffix. For example, KV-440X-40-BSP-FFKM-PA denotes a 40 mm KV-440X with BSPP "
               "ports, FFKM seals and a pneumatic actuator."),
        ("p", "16.2 Orders that do not state the seal option are supplied with the standard seal for the model. "
               "Kestrelvale will not accept a claim arising from an unspecified seal in a service for which "
               "the standard seal is unsuitable."),
        ("table", {
            "caption": "Ordering code fields",
            "headers": ["Field", "Values", "Default"],
            "rows": [
                ["Model", "KV-440, KV-440X", "None "],
                ["Nominal bore", "25, 32, 40, 50", "None"],
                ["Connection", "BSP, FLG", "FLG for 50 mm"],
                ["Seal", "FKM, FFKM", "FKM for KV-440; FFKM for KV-440X"],
                ["Accessory", "PA, PT, LH, ES, SJ, none", "none"],
            ],
            "widths": [24, 46, 30],
            "align": ["LEFT", "LEFT", "LEFT"],
        }),
        ("p", "16.3 Valves are individually boxed with a desiccant sachet and a copy of the test certificate. "
               "BSPP models are supplied with plastic thread protectors, which must be removed before "
               "installation."),
        ("p", "16.4 Storage. Valves may be stored in the original packaging for up to 24 months in a dry, "
               "frost-free environment between 5 \u00b0C and 35 \u00b0C. Seals have a shelf life of five years "
               "from the date of manufacture; the date is printed on the seal bag."),
        ("p", "16.5 Handling. Valves above 4 kg must be lifted by the body, not by the actuator or the "
               "handwheel. Dropped valves must be re-tested before installation."),
        ("h1", "17. Declarations and approvals"),
        ("p", "17.1 Each shipment is accompanied by a declaration of conformity referencing PED 2014/68/EU, "
               "the applicable category and the notified body number where required."),
        ("p", "17.2 The KV-440 series holds a WRAS approval for potable water only when supplied with the "
               "WRAS-listed seal option. The standard FKM seal is not WRAS listed."),
        ("p", "17.3 The following approvals are held for the series as a whole: ISO 9001:2015 (certificate "
               "FM 581204), PED category II and III, and UKCA marking for the Great Britain market."),
        ("p", "17.4 The KV-440X is approved for marine service by two classification societies. Customer "
               "approvals for the German and Dutch utility frameworks were in progress at the date of this "
               "revision and are not yet complete."),
        ("p", "17.5 Requests for customer-specific declarations should be directed to the Engineering "
               "department, quoting the sales order number."),
        ("h1", "18. Troubleshooting"),
        ("table", {
            "headers": ["Symptom", "Likely cause", "Action"],
            "rows": [
                ["Leakage at the seat in the first month", "Debris trapped during installation", "Flush, strip and inspect the seat"],
                ["Leakage through the stem packing", "Packing compressed or incompatible", "Retorque; replace packing if leakage continues"],
                ["Stiff operation", "Scale or coating on the stem; incorrect lubricant", "Clean and re-lubricate with the approved grease"],
                ["Seal swelling", "Incompatible medium with FKM", "Replace with FFKM and confirm the medium"],
                ["Actuator will not stroke fully", "Supply pressure below 4 bar", "Check regulator and air line sizing"],
                ["Cracking at the body casting", "Water hammer or over-pressure", "Isolate, replace the body and review the system surge"],
            ],
            "widths": [30, 32, 38],
            "align": ["LEFT", "LEFT", "LEFT"],
        }),
        ("p", "18.1 A valve that has leaked in service must not be re-used on a different medium without a new "
                "declaration of conformity. Seal materials absorb small quantities of the medium and may "
                "release them into a subsequent process."),
        ("h1", "19. Revision history"),
        ("table", {
            "headers": ["Revision", "Date", "Change", "ECN"],
            "rows": [
                ["A", "14 May 2019", "Initial release, KV-440 only", "ECN-0441"],
                ["B", "4 March 2024", "Added 50 mm flanged model; revised seat material", "ECN-0912"],
                ["C", "12 September 2026", "Added KV-440X; revised derating table; new section 11.4", "ECN-1388"],
            ],
            "widths": [14, 22, 48, 16],
            "align": ["LEFT", "LEFT", "LEFT", "LEFT"],
        }),
        ("p", "Revision C is the first revision to cover more than one pressure class. Customers holding "
              "revision B should request the revision C summary of changes."),
        ("p", "19.1 Revision C does not obsolete the KV-440. Both models remain in the catalogue; the KV-440 is "
               "intended for legacy systems, spares and replacement, and the KV-440X for new installations "
               "above 25 bar."),
        ("p", "19.2 Customers that require a specific revision to be maintained for an approved system should "
               "record the requirement in their purchase order."),
        ("h1", "Appendix A \u2014 Spare parts and service kits"),
        ("table", {
            "headers": ["Kit code", "Contents", "Applies to", "Recommended interval"],
            "rows": [
                ["PS-220-25", "2 seals, 1 seat, 1 packing, grease", "KV-440-25", "25,000 cycles or 3 years"],
                ["PS-220-32", "2 seals, 1 seat, 1 packing, grease", "KV-440-32", "25,000 cycles or 3 years"],
                ["PS-220-40", "2 seals, 1 seat, 1 packing, grease", "KV-440-40", "25,000 cycles or 3 years"],
                ["PS-220-50", "2 seals, 1 seat, 1 packing, grease", "KV-440-50", "25,000 cycles or 3 years"],
                ["PS-310-40", "2 FFKM seals, 1 PEEK seat, 1 packing", "KV-440X-40", "50,000 cycles or 5 years"],
                ["PS-310-50", "2 FFKM seals, 1 PEEK seat, 1 packing", "KV-440X-50", "50,000 cycles or 5 years"],
                ["AC-40-SK", "Actuator seal set and filter", "AC-40 actuator", "2 years"],
            ],
            "widths": [16, 38, 22, 24],
            "align": ["LEFT", "LEFT", "LEFT", "LEFT"],
        }),
        ("p", "A.1 Kits are supplied with a certificate of conformity for the seal compound. Kits must not be "
               "mixed between models: the KV-440X seat is PEEK and will not seal correctly in a KV-440 body "
               "that has been machined for a PTFE seat."),
        ("h1", "Appendix B \u2014 Declaration of conformity (extract)"),
        ("p", "The declaration supplied with each valve states: the manufacturer (Kestrelvale Manufacturing "
               "Ltd, Sheffield); the product description and model; the directive applied (2014/68/EU); the "
               "conformity assessment procedure; the notified body, where applicable; the maximum allowable "
               "working pressure and temperature range; and the signature of the authorised representative."),
        ("table", {
            "headers": ["Field", "KV-440", "KV-440X"],
            "rows": [
                ["Directive", "2014/68/EU", "2014/68/EU"],
                ["Category", "II", "III"],
                ["Notified body", "0516", "0516"],
                ["MAWP at 20 \u00b0C", "25 bar", "40 bar"],
                ["Temperature range", "\u221220 to 120 \u00b0C", "\u221230 to 150 \u00b0C"],
                ["UKCA marking", "Yes", "Yes"],
            ],
            "widths": [34, 33, 33],
            "align": ["LEFT", "LEFT", "LEFT"],
        }),
        ("p", "B.1 The declaration is issued per shipment, not per valve, where the shipment contains valves of "
               "a single model and pressure class. Mixed shipments require separate declarations."),
        ("p", "B.2 A copy of the full declaration is available from the Engineering department on request, "
               "quoting the sales order number and the serial number range."),
    ],
}


MINUTES = {
    "filename": "Board_Meeting_Minutes_2026.docx",
    "kind": "docx",
    "title": "Board Meeting Minutes 2026",
    "blocks": [
        ("h1", "KESTRELVALE MANUFACTURING LTD"),
        ("p", "Minutes of the board of directors"),
        ("p", "Extracts for the year ended 31 December 2026, circulated to the board on 8 January 2027. These "
              "extracts are not verbatim; they record the resolutions passed and the principal matters "
              "discussed."),
        ("h1", "Meeting held 12 February 2026"),
        ("p", "Present: M. Ellery (Chair), D. Okafor, R. Thorne, P. Raghunathan, G. Lansdowne. In attendance: "
              "H. Marsh (Company Secretary), T. Wieczorek (Head of Procurement, items 4 to 6)."),
        ("p", "1. Minutes of the previous meeting were approved."),
        ("p", "2. Trading update. The Chief Executive reported that January revenue was 3.1% below budget, "
              "principally because two utility framework call-offs had slipped into February. The board noted "
              "the position."),
        ("p", "3. Storm damage. The Chief Financial Officer reported that the storm of 18 January had damaged the "
              "roof of Bay 3 at Sheffield. Production had resumed after four days. The estimated cost was "
              "\u00a30.4m, of which \u00a30.31m was expected to be recovered from insurers. The board noted "
              "that the incident occurred after the 2025 balance sheet date and required no adjustment to the "
              "2025 accounts."),
        ("p", "4. Procurement exception EX-2026-03. The Head of Procurement presented a request under clause 7 "
              "of PRO-PR-004 for an exception covering (a) the continuation of single-source supply from "
              "Tarnwell Polymers Ltd pending execution of the variation deed, and (b) retention of the existing "
              "\u00a3250,000 liability cap in the period before the deed takes effect, which is below the "
              "\u00a3500,000 floor in clause 6.4 for critical components."),
        ("p", "After discussion, the board RESOLVED to approve exception EX-2026-03 for a period of twelve "
              "months, subject to ratification by the Audit Committee and to a condition that the variation "
              "deed be executed before 30 June 2026. The compensating controls noted were the supplier's "
              "\u00a35.0m product liability insurance, tooling ownership and batch traceability."),
        ("p", "5. The board noted the internal audit plan for 2026, which gives priority to procurement and "
              "inventory."),
        ("h1", "Meeting held 14 May 2026"),
        ("p", "Present: M. Ellery (Chair), D. Okafor, R. Thorne, P. Raghunathan, G. Lansdowne. In attendance: "
              "H. Marsh, F. Adeyemi (Head of Internal Audit, item 3)."),
        ("p", "1. Audit Committee report. P. Raghunathan reported that the Audit Committee had met on 7 May 2026 "
              "and had RATIFIED exception EX-2026-03 approved by the board on 12 February 2026, noting that the "
              "arrangement was temporary and that the variation deed was expected to be signed in June."),
        ("p", "2. Going concern. The Committee had reviewed the going concern paper and was satisfied with the "
              "approach taken for the 2026 interim review."),
        ("p", "3. Internal audit. F. Adeyemi presented the interim findings on procurement. The Committee noted "
              "that the principal polymer contract had not been competitively tendered and asked that the "
              "position be addressed through the forthcoming variation rather than deferred to 2028."),
        ("h1", "Meeting held 18 June 2026"),
        ("p", "Present: M. Ellery (Chair), D. Okafor, R. Thorne, P. Raghunathan, G. Lansdowne. In attendance: "
              "H. Marsh, T. Wieczorek (items 3 and 4)."),
        ("p", "1. Variation of the Tarnwell Polymers agreement. The Chief Financial Officer presented the "
              "negotiated terms of a variation deed with Tarnwell Polymers Ltd. The principal terms were:"),
        ("bullets", [
            "extension of the term from 28 February 2028 to 28 February 2031;",
            "a price reduction of 4.5% effective from 1 July 2026;",
            "replacement of the flat 0.5% rebate with tiered rebates of 1.0% to 2.0% above \u00a315.0m;",
            "an increase in the liability cap from \u00a3250,000 to \u00a3750,000;",
            "termination for convenience extended from 90 days to 180 days, with an early termination fee;",
            "delivery terms changed from DAP Leeds to DDP Kestrelvale Leeds;",
            "payment terms reduced from 60 days to 45 days; and",
            "a new compliance audit right, exercisable once in any twelve months.",
        ]),
        ("p", "The Chair noted that the price reduction was lower than the 6% target set in February, but that "
              "the extension of term and the increase in the liability cap represented significant value. The "
              "board discussed the early termination fee and accepted it as a reasonable price for a longer "
              "term."),
        ("p", "2. The board RESOLVED to approve the variation deed on the terms presented, and to authorise the "
              "Chief Financial Officer to execute the deed on behalf of the company. The board further RESOLVED "
              "that exception EX-2026-03 would lapse on execution of the deed."),
        ("p", "3. Procurement policy. The Head of Procurement confirmed that the revised policy (version 4.2) "
              "had been in force since 1 January 2026 and that the tender threshold was now \u00a3150,000. The "
              "board noted that the 2023 agreement predated the policy and that compliance would be assessed at "
              "the next variation."),
        ("p", "4. Capital. The board approved \u00a31.2m for the Leeds automation project, within the previously "
              "approved envelope."),
        ("h1", "Meeting held 16 July 2026"),
        ("p", "Present: M. Ellery (Chair), D. Okafor, R. Thorne, P. Raghunathan, G. Lansdowne. In attendance: "
              "H. Marsh, J. Peel (Group Financial Controller, item 2)."),
        ("p", "1. Minutes of 18 June 2026 were approved. The Chief Financial Officer confirmed that the "
              "variation deed with Tarnwell Polymers Ltd had been executed on 18 June 2026 and that the "
              "revised terms applied from 1 July 2026, with the price reduction taking effect on 1 August "
              "2026. The Chair asked that a summary of the commercial terms be circulated to the board."),
        ("p", "2. Finance report. J. Peel presented the June management accounts. Revenue for the six months "
              "to June was 3.4% ahead of the prior year and gross margin was 33.8%, 120 basis points below "
              "budget. The shortfall was attributed to unrecovered freight in Industrial Coatings and to a "
              "change in product mix. The board asked for a pricing review at the September meeting."),
        ("p", "3. ERP programme. The Chief Financial Officer reported that the ERP migration had been "
              "completed on 14 March 2026 and that 14 duplicate vendor sub-accounts had been identified. "
              "Finance had been asked to consolidate them by the end of August. The board noted that the "
              "duplicate payment report would need to be reconfigured."),
        ("p", "4. Health and safety. Two reportable accidents had occurred in the year to date, both at "
              "Sheffield and both involving manual handling. The board asked for a review of handling aids "
              "in the despatch area."),
        ("p", "5. Cyber. A tabletop exercise had been completed in June. The board noted the intention to "
              "commission external penetration testing in the third quarter."),
        ("h1", "Meeting held 10 September 2026"),
        ("p", "Present: M. Ellery (Chair), D. Okafor, R. Thorne, P. Raghunathan, G. Lansdowne. In attendance: "
              "H. Marsh, F. Adeyemi."),
        ("p", "1. Internal audit interim report. F. Adeyemi presented the interim findings for the period to "
              "30 September 2026. The board noted the two high findings (F-01 and F-04) and the repeat finding "
              "on stock variance (F-08). The board asked that remediation be tracked monthly and reported to "
              "the Audit Committee."),
        ("p", "2. Rebate accrual. The Chief Financial Officer confirmed that the Tarnwell rebate had not been "
              "accrued in the management accounts for the nine months to 30 September 2026 and that a monthly "
              "accrual would be introduced. The board noted that the full-year amount would be recognised in "
              "the 2026 financial statements."),
        ("p", "3. Dividend. The board approved the payment of an interim dividend of 3.10p per ordinary share, "
              "amounting to \u00a31,240,000, payable on 30 September 2026."),
        ("p", "4. Trading. Revenue for the eight months to August was 4.8% ahead of the prior year. The Chief "
              "Executive noted that on-time delivery remained below target at 94.3%."),
        ("h1", "Meeting held 21 October 2026"),
        ("p", "Present: M. Ellery (Chair), D. Okafor, R. Thorne, P. Raghunathan, G. Lansdowne. In attendance: "
              "H. Marsh, T. Wieczorek (item 4)."),
        ("p", "1. Q3 trading. The Chief Executive presented the results for the nine months to September. "
              "Revenue was \u00a3116.9m against \u00a3111.2m in the prior year. Gross margin had fallen to 34.1% "
              "and operating profit to \u00a39.8m. The board noted that on-time delivery had improved to 94.2% "
              "in the quarter but remained below the 95% service credit threshold, and asked management to "
              "quantify the likely credit before the December meeting."),
        ("p", "2. Inventory. The Chief Financial Officer reported inventory of \u00a319.4m, or 69 days of cost "
              "of sales, including a deliberate FFKM buffer of \u00a31.8m ahead of a supplier shutdown. The board "
              "restated its expectation that inventory should reach 60 days by December 2027."),
        ("p", "3. Capacity. The board considered the case for a third annealing furnace at Sheffield. The "
              "Chief Executive explained that the existing furnaces constrained valve-body output at "
              "approximately 81% utilisation. The board asked for a final proposal in December."),
        ("p", "4. Procurement. The Head of Procurement reported that the variation deed had been executed and "
              "that the price reduction applied from 1 August 2026. He confirmed that the saving would be "
              "reported to the board on an annualised basis and that the rebate would be accrued at the year "
              "end rather than monthly."),
        ("h1", "Meeting held 3 December 2026"),
        ("p", "Present: M. Ellery (Chair), D. Okafor, R. Thorne, P. Raghunathan, G. Lansdowne. In attendance: "
              "H. Marsh, T. Wieczorek (item 2)."),
        ("p", "1. Final internal audit report. The board received report IA-2026-04 and noted that management "
              "had accepted all eight findings. The board asked that the exception register be reported "
              "quarterly."),
        ("p", "2. Contract register. The Head of Procurement reported that contract coverage had risen to 94.1% "
              "of addressable spend and that three register records remained outstanding."),
        ("p", "3. Capital. The board approved \u00a34.2m for a third annealing furnace at Sheffield, to be "
              "commissioned in the second half of 2027. The board noted that this was the only material capital "
              "project approved for 2027 and that the remaining 2027 capital programme would be considered at "
              "the February 2027 meeting."),
        ("p", "4. Dividends. The board indicated its intention to recommend a final dividend of 4.10p per "
              "ordinary share for 2026, subject to the year-end results."),
        ("p", "5. Annual report. The board noted the timetable for approval of the 2026 financial statements in "
              "March 2027."),
        ("p", "6. Cyber and data. The Chief Financial Officer reported that the penetration test commissioned "
              "in July had identified two medium-severity issues in the new ERP environment, both remediated. "
              "No data loss had occurred."),
        ("p", "7. Subsidiary matters. The board noted the dormant status of Kestrelvale Coatings Ltd and "
              "approved the filing of dormant accounts. The board also noted that the 2027 insurance programme "
              "would be placed in January 2027 and that the product liability limit would be reviewed at that "
              "point."),
        ("p", "8. Any other business. The Chair noted that the Audit Committee would meet on 4 December 2026 to "
              "consider the final internal audit report and the external audit plan, and that the board would "
              "receive a further report on the Tarnwell relationship at its February 2027 meeting."),
        ("p", "These extracts were approved by the Chair on 8 January 2027."),
    ],
}


QBR_SLIDES = [
    {
        "title": "Q3 2026 Business Review",
        "subtitle": "Kestrelvale Manufacturing Ltd \u00b7 22 October 2026 \u00b7 Board and senior leadership",
        "bullets": [],
        "layout": "title",
    },
    {
        "title": "Agenda",
        "bullets": [
            "Trading performance \u2014 nine months to September",
            "Segment review",
            "Procurement and the Tarnwell variation",
            "Operational metrics: delivery, quality, inventory",
            "Internal audit remediation",
            "Capital and liquidity",
            "Priorities for Q4 and 2027",
        ],
        "layout": "bullets",
    },
    {
        "title": "Trading performance",
        "bullets": [],
        "kpis": [
            ("Revenue (9M)", "\u00a3116.9m", "+6.1% vs prior year"),
            ("Gross margin", "34.1%", "\u2212104 bps"),
            ("Operating profit (9M)", "\u00a39.8m", "\u22127.4%"),
            ("Order intake", "\u00a3124.6m", "+8.7%"),
            ("Order book", "\u00a346.9m", "+13.8%"),
            ("Net debt", "\u00a321.6m", "\u2212\u00a35.9m"),
        ],
        "layout": "kpi",
        "notes": "Revenue for the nine months to 30 September 2026 was \u00a3116.9m against \u00a3111.2m in the "
                 "prior year. Growth is stated at 6.1% on a constant-currency basis.",
    },
    {
        "title": "Segment performance",
        "bullets": [
            "Fluid Handling: \u00a355.6m, +4.9%, margin held by surcharge recovery",
            "Precision Seals: \u00a330.4m, +2.8%, KV-440X launch costs absorbed",
            "Distribution & Service: \u00a320.1m, +8.2%, fourth year of growth",
            "Industrial Coatings: \u00a310.8m, +6.4%, margin pressure from German tender",
        ],
        "layout": "bullets",
    },
    {
        "title": "Procurement \u2014 Tarnwell variation",
        "bullets": [
            "Variation deed executed 18 June 2026, effective 1 July 2026",
            "Price reduction of 4.5% applied to schedule prices",
            "Annualised saving of \u00a3841k versus the pre-variation baseline",
            "Term extended to 28 February 2031; liability cap raised to \u00a3750k",
            "Tiered rebate now 1.0% to 2.0% above \u00a315.0m of annual spend",
            "New compliance audit right once every twelve months",
        ],
        "layout": "bullets",
        "notes": "The saving is calculated by applying the negotiated percentage reduction to the annualised "
                 "run-rate spend of \u00a318.7m at the time of signature.",
    },
    {
        "title": "Supplier spend",
        "bullets": [
            "Total supplier spend \u00a3104.2m for the nine months",
            "Tarnwell Polymers: \u00a317.9m, 17.2% of spend",
            "Aalton Steel: \u00a321.4m, 20.5% of spend",
            "Spend under contract improved from 88.7% to 94.1%",
            "Eleven suppliers still without a modern slavery statement",
        ],
        "layout": "bullets",
    },
    {
        "title": "Delivery and quality",
        "bullets": [
            "On-time delivery 94.2% in Q3 (target 96%, contractual floor 95%)",
            "Customer defects 310 PPM in Q3 (target \u2264 250)",
            "Two expedited air freight shipments in September, cost \u00a30.08m",
            "Corrective action plan submitted to Tarnwell on 12 October 2026",
        ],
        "layout": "bullets",
        "notes": "The Q3 delivery figure is calculated on order lines delivered in full and on time. Tarnwell "
                 "Polymers invoiced \u00a34.48m in the quarter. Service credits under Schedule 3 have not "
                 "yet been quantified.",
    },
    {
        "title": "Inventory and working capital",
        "bullets": [
            "Inventory \u00a319.4m at 30 September, 69 days of cost of sales",
            "FFKM buffer of \u00a31.8m held ahead of the supplier shutdown",
            "Receivable days reduced to 56",
            "Payable days 58, within policy",
        ],
        "layout": "bullets",
    },
    {
        "title": "Internal audit remediation",
        "table": {
            "headers": ["Ref", "Finding", "Status"],
            "rows": [
                ["F-01", "Contract not tendered", "Business case due Apr 2027"],
                ["F-02", "Rebate accrual", "Monthly accrual live"],
                ["F-03", "Retrospective POs", "Weekly report live"],
                ["F-04", "Liability cap", "Remediated by deed"],
                ["F-06", "Duplicate payment", "Closed"],
                ["F-08", "Stock variance", "Investigation ongoing"],
            ],
        },
        "layout": "table",
    },
    {
        "title": "Capital and liquidity",
        "bullets": [
            "\u00a340.0m revolving facility maturing 31 March 2029; \u00a316.0m undrawn",
            "Covenant headroom 1.4x at 30 September",
            "Capex 9M \u00a36.4m, full-year forecast \u00a39.3m",
            "Annealing furnace (\u00a34.2m) approved for 2027",
        ],
        "layout": "bullets",
    },
    {
        "title": "People",
        "bullets": [
            "Average headcount 1,248 for the nine months",
            "Voluntary attrition 13.1%, up from 11.2%",
            "42 CNC setters recruited; 38 vacancies remain",
            "Two reportable accidents year to date",
        ],
        "layout": "bullets",
    },
    {
        "title": "Priorities for Q4 and 2027",
        "bullets": [
            "Recover on-time delivery above 95% before year end",
            "Close F-01 business case and F-08 investigation",
            "Reduce inventory to 60 days by December 2027",
            "Complete KV-440X customer approvals in Germany and the Netherlands",
            "Prepare the 2027 capital programme for the February board",
        ],
        "layout": "bullets",
    },
]

QBR = {
    "filename": "Q3_2026_Business_Review.pptx",
    "kind": "pptx",
    "title": "Q3 2026 Business Review",
    "slides": QBR_SLIDES,
}
