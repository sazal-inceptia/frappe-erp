# Inceptia ERP — মডিউলভিত্তিক Working Process ইনডেক্স (বাংলা)

প্রতিটি মডিউলের **বিস্তারিত Working Process**, **DocTypes**, **Cross-Module সংযোগ**, ও **টেস্টিং ধাপ** আলাদা আলাদা ফাইলে দেওয়া হয়েছে।

---

## পুরো সিস্টেম যেভাবে একসাথে কাজ করে (Big Picture Flow)

```text
[CRM: Lead / Opportunity] ──▶ [Sales: Quotation → Sales Order → Delivery Note → Sales Invoice] ──▶ [Accounting: GL & Payment]
                                      ▲                                                                    ▲
[Tender: Selling Bid] ────────────────┘                                                                    │
[Tender: Buying Bid / CS] ────▶ [Purchase: PO → Purchase Receipt → Purchase Invoice] ──────────────────────┤
                                                      │                                                    │
                                                      ▼                                                    │
                                              [Inventory: Stock Balance & Ledger]                          │
                                                                                                           │
[HR & Payroll: ADMS Attendance → Leave → Salary Slip] ─────────────────────────────────────────────────────┤
[Loan Management: Loan → Disbursement → Repayment] ────────────────────────────────────────────────────────┤
[Inceptia Executive: Operational Expense + BI Reports] ◄───────────────────────────────────────────────────┘
```

---

## মডিউল তালিকা (১–১৪)

1. **[Inceptia Executive](./modules/01_inceptia_executive.md)** — Executive BI Dashboard, Operational Expense Workflow, Bank/Cash Book
2. **[Accounting](./modules/02_accounting.md)** — Chart of Accounts, Auto GL Posting, Payment Reconciliation, Assets, Financial Reports
3. **[CRM](./modules/03_crm.md)** — Lead, Follow-up, Opportunity Pipeline, Customer & Quotation Conversion
4. **[Sales](./modules/04_sales.md)** — Quotation, Sales Order, Delivery Note (Stock Out), Sales Invoice (GL), Returns & Payments
5. **[Purchase](./modules/05_purchase.md)** — Material Request, RFQ, Supplier Quotation, Purchase Order, Purchase Receipt, Purchase Invoice
6. **[Inventory](./modules/06_inventory.md)** — Item, Warehouse, Stock Entry (Receipt/Issue/Transfer), FIFO/Moving Avg Valuation, Reorder & Audit
7. **[Projects](./modules/07_projects.md)** — Project, Task & Checklist, Timesheet, Resource Allocation & Project Profitability
8. **[Tender](./modules/08_tender.md)** — Selling & Buying Tenders, BOQ, Checklist, EMD/PG/BG, Auto L1/L2 Ranking, Approval Workflow, 1-Click ERP Conversions, Daily Alerts & Print Formats *(অতিরিক্ত ডক: [TENDER_MANAGEMENT_PROCESS_BN.md](./TENDER_MANAGEMENT_PROCESS_BN.md))*
9. **[HR & Payroll](./modules/09_hr_and_payroll.md)** — Employee, Document Expiry, Biometric ADMS Attendance, Leave Workflow, Payroll & Salary Slip
10. **[Loan Management](./modules/10_loan_management.md)** — Loan Product, Application & Approval Workflow, Disbursement, Repayment Schedule
11. **[VAT Compliance](./modules/11_vat_compliance.md)** — BD VAT Setup, Input/Output VAT, Smart Vat Challan (Beta)
12. **[Helpdesk](./modules/12_helpdesk.md)** — Support Tickets, Agent Assignment, SLA Timer, Resolution
13. **[Insights](./modules/13_insights.md)** — No-Code Data Sources, Visual Query Builder, Custom Charts & Dashboards
14. **[System](./modules/14_system.md)** — Users, Role-Based Clean Desk Access, Workflows, Notifications & Scheduled Job Logs
