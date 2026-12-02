# Network Knight — Senior Design 2026–2027

## Project tracker

Initial tracking baseline, December 2, 2026. Statuses are provisional until reviewed by the team. Existing alpha builds and documentation are preserved. Owners and dates are not inferred.

| ID | Task | Category | Semester | Status | Owner | Due date | Evidence / PR |
|---|---|---|---|---|---|---|---|
| NK-01 | Project scope and objectives | Planning | Fall | Verify | TBD | TBD | Pending verification |
| NK-02 | Stakeholder identification | Research | Fall | Verify | TBD | TBD | Pending verification |
| NK-03 | Joseph Wynn stakeholder meeting (October 21) | Research | Fall | Completed; evidence pending | TBD | TBD | Pending verification |
| NK-04 | Functional and nonfunctional requirements | Documentation | Fall | Needs review | TBD | TBD | Pending verification |
| NK-05 | Technical feasibility | Research | Fall | Verify | TBD | TBD | Pending verification |
| NK-06 | Initial system design | Design | Fall | Verify | TBD | TBD | Pending verification |
| NK-07 | Detailed system design and diagrams | Design | Fall | Needs revision | TBD | TBD | Pending verification |
| NK-08 | September meeting minutes | Documentation | Fall | Verify file | TBD | TBD | Pending verification |
| NK-09 | October meeting minutes | Documentation | Fall | Verify file | TBD | TBD | Pending verification |
| NK-10 | November meeting minutes | Documentation | Fall | Verify file | TBD | TBD | Pending verification |
| NK-11 | Dashboard development | Frontend | Fall/Spring | In progress | TBD | TBD | Pending verification |
| NK-12 | Windows event log agent | Backend | Fall/Spring | Verify | TBD | TBD | Pending verification |
| NK-13 | FastAPI integration | Backend | Fall/Spring | Verify | TBD | TBD | Pending verification |
| NK-14 | AI threat detection | Development | Spring | Verify | TBD | TBD | Pending verification |
| NK-15 | Severity-based alerts and SLA | Development | Spring | Planned | TBD | TBD | Pending verification |
| NK-16 | System testing | Testing | Spring | Planned | TBD | TBD | Pending verification |
| NK-17 | Final presentation | Deliverable | Spring | Planned | TBD | TBD | Pending verification |

## Contribution tracking

Record actual work, original completion dates where known, contributors, and links to commits, pull requests or documents. Do not backdate commits or infer individual authorship.

| Team member / GitHub username | Task ID | Work completed | Date | Evidence |
|---|---|---|---|---|

## Workflow

Use GitHub Issues for tasks, assign confirmed owners, link pull requests, and update status after review. Upload finalized documents to the existing docs folders. Keep credentials and sensitive logs out of the repository.


## Fall design evidence (documents supplied December 2, 2026)

| Source | Date | Evidence |
|---|---|---|
| SeniorDesignPlanning1.docx | Fall 2026 | 15-week plan, competitor research, draft scope |
| Senior_Design_Requirements_and_Use_Cases.docx | Mentor review October 5 | 18 functional requirements, five measurable nonfunctional requirements, individual use cases |
| Initial_System_Design.pdf | October 20 | Proposed three-tier architecture, schema, technology choices, benchmarks; also describes a local Windows/PowerShell/Node.js/SQLite prototype |
| Senior_Design_Detailed_System_Design.pdf | October 29 | Architecture, ERD, DFDs, STRIDE, test plan, October 28 synthetic-data dashboard demo |

Original attachments are not uploaded by this text-only update.

### Documented individual use-case authorship

| Contributor | Use case | Evidence |
|---|---|---|
| Emily Koss | Label Alert Based on Threat Level | Requirements, p. 9 |
| Tyler Thomas | Investigate Security Alert | Requirements, pp. 9–10 |
| Terrynn Armstrong | Search and Filter Events | Requirements, pp. 10–11 |
| Arif Anik | Update Alert Status | Requirements, pp. 11–12 |
| Entire team | Analyze Logs for Threats | Requirements, p. 8 |

### Fall milestone evidence

| Weeks | Milestone | Evidence status |
|---|---|---|
| 1–2 | Scope and stakeholders | Documented |
| 3–4 | SIEM research | Competitor research documented |
| 5–6 | Log sources | Partially documented; confirm supported sources |
| 7–8 | Threat detection | Partially documented |
| 9 | AI research | Isolation Forest candidate; final model not confirmed |
| 10 | Technology selection | Proposed stack; reconcile prototype |
| 11 | Architecture | Documented |
| 12 | Severity and detection | Needs refinement |
| 13 | UI/UX | October 28 synthetic demo documented |
| 14 | Test plan | Documented; results not established |
| 15 | Implementation backlog | Partially documented |
| Final | Design review | Revision pending |

### Spring acceptance targets

| Target | Criterion |
|---|---|
| Usability | At least 80% of users complete core tasks unaided |
| Dashboard | Requested information within 3 seconds |
| Log processing | At least 95% analyzed within 5 seconds |
| Authentication | 100% of defined unauthenticated test attempts blocked |
| Reliability | At least 99% of valid supported logs processed without application failure |
| AI evaluation | Precision, recall and false-positive rate on labeled data; numeric targets TBD |
| Additional detailed-design goals | 10 events/sec for 10 minutes; most rule alerts within 30 seconds; filtered search under 3 seconds on 100,000 logs |

### Open design reconciliation

- Confirm whether the target stack is React/FastAPI/PostgreSQL or the documented local Node.js/SQLite prototype, and distinguish implemented features from planned features.
- Confirm Windows versus Linux initial log source and collection technology.
- Reconcile seven-table initial proposed schema with six-table detailed design; preserve AI results, model version and multi-event evidence requirements.
- Confirm alert status and severity vocabulary, AI classification, explanations, correlation, investigation suggestions and feedback.
- Confirm severity-based SLA escalation requirements with mentor and add acceptance tests.
- Remove unrelated quiz text from the requirements reliability section and reconcile stakeholder names before final submission.
- Obtain revised requirements, professor feedback, meeting minutes, confirmed owners and due dates. No implementation or test success is inferred from design documents.
