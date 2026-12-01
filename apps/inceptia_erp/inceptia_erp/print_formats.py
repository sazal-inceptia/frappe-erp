"""Commercial-grade Jinja Print Formats and Letter Head for Inceptia ERP."""

import frappe

BASE_CSS = """
.inceptia-pf { font-family: 'Inter', 'Helvetica Neue', Arial, sans-serif; color: #1f2937; font-size: 12px; line-height: 1.45; }
.inceptia-header { display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 2px solid #0f172a; padding-bottom: 12px; margin-bottom: 16px; }
.inceptia-brand h2 { margin: 0; font-size: 18px; color: #0f172a; letter-spacing: 0.3px; }
.inceptia-brand p { margin: 2px 0 0; color: #64748b; font-size: 11px; }
.inceptia-doc-title { text-align: right; }
.inceptia-doc-title h1 { margin: 0; font-size: 20px; color: #0f172a; text-transform: uppercase; letter-spacing: 0.6px; }
.inceptia-doc-title .doc-meta { margin-top: 4px; font-size: 11px; color: #475569; }
.inceptia-grid { width: 100%; border-collapse: collapse; margin-bottom: 14px; }
.inceptia-grid td { vertical-align: top; padding: 6px 8px; border: 1px solid #e2e8f0; width: 50%; }
.inceptia-label { font-size: 10px; text-transform: uppercase; color: #64748b; font-weight: 600; margin-bottom: 3px; }
.inceptia-table { width: 100%; border-collapse: collapse; margin-bottom: 14px; }
.inceptia-table th { background: #0f172a; color: #ffffff; text-align: left; padding: 7px 8px; font-size: 11px; font-weight: 600; }
.inceptia-table td { padding: 6px 8px; border-bottom: 1px solid #e2e8f0; font-size: 11px; }
.inceptia-table .text-right, .inceptia-table th.text-right { text-align: right; }
.inceptia-totals { width: 42%; margin-left: auto; border-collapse: collapse; margin-bottom: 18px; }
.inceptia-totals td { padding: 5px 8px; border-bottom: 1px solid #e2e8f0; font-size: 11px; }
.inceptia-totals tr.grand td { font-weight: 700; font-size: 13px; background: #f8fafc; border-top: 2px solid #0f172a; border-bottom: 2px solid #0f172a; }
.inceptia-footer { margin-top: 28px; display: flex; justify-content: space-between; font-size: 11px; color: #475569; }
.inceptia-sign { width: 30%; border-top: 1px solid #94a3b8; padding-top: 4px; text-align: center; }
"""

SALES_INVOICE_HTML = """
<div class="inceptia-pf">
  <div class="inceptia-header">
    <div class="inceptia-brand">
      <h2>{{ doc.company }}</h2>
      <p>INCEPTIA ERP &bull; Commercial Tax Invoice</p>
    </div>
    <div class="inceptia-doc-title">
      <h1>Tax Invoice</h1>
      <div class="doc-meta">
        <strong>No:</strong> {{ doc.name }}<br>
        <strong>Date:</strong> {{ doc.get_formatted("posting_date") }}<br>
        <strong>Due Date:</strong> {{ doc.get_formatted("due_date") }}
      </div>
    </div>
  </div>

  <table class="inceptia-grid">
    <tr>
      <td>
        <div class="inceptia-label">Billed To</div>
        <strong>{{ doc.customer_name or doc.customer }}</strong><br>
        {% if doc.address_display %}{{ doc.address_display }}{% endif %}
        {% if doc.tax_id %}<br>Tax ID: {{ doc.tax_id }}{% endif %}
      </td>
      <td>
        <div class="inceptia-label">Invoice Details</div>
        <strong>Status:</strong> {{ doc.status }}<br>
        <strong>Currency:</strong> {{ doc.currency }}<br>
        {% if doc.po_no %}<strong>Customer PO:</strong> {{ doc.po_no }}<br>{% endif %}
        {% if doc.cost_center %}<strong>Cost Center:</strong> {{ doc.cost_center }}{% endif %}
      </td>
    </tr>
  </table>

  <table class="inceptia-table">
    <thead>
      <tr>
        <th style="width: 6%;">#</th>
        <th style="width: 44%;">Item &amp; Description</th>
        <th class="text-right" style="width: 12%;">Qty</th>
        <th class="text-right" style="width: 18%;">Rate</th>
        <th class="text-right" style="width: 20%;">Amount</th>
      </tr>
    </thead>
    <tbody>
      {% for item in doc.items %}
      <tr>
        <td>{{ loop.index }}</td>
        <td><strong>{{ item.item_name or item.item_code }}</strong>{% if item.description and item.description != item.item_name %}<br><span style="color:#64748b;">{{ item.description }}</span>{% endif %}</td>
        <td class="text-right">{{ item.get_formatted("qty") }} {{ item.uom or "" }}</td>
        <td class="text-right">{{ item.get_formatted("rate") }}</td>
        <td class="text-right">{{ item.get_formatted("amount") }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>

  <table class="inceptia-totals">
    <tr><td>Net Total</td><td class="text-right" style="text-align:right;">{{ doc.get_formatted("net_total") }}</td></tr>
    {% for tax in doc.taxes %}
    <tr><td>{{ tax.description }}</td><td style="text-align:right;">{{ tax.get_formatted("tax_amount") }}</td></tr>
    {% endfor %}
    <tr class="grand"><td>Grand Total</td><td style="text-align:right;">{{ doc.get_formatted("grand_total") }}</td></tr>
    {% if doc.outstanding_amount %}
    <tr><td>Outstanding</td><td style="text-align:right;">{{ doc.get_formatted("outstanding_amount") }}</td></tr>
    {% endif %}
  </table>

  {% if doc.terms %}<div style="margin-top:10px;"><div class="inceptia-label">Terms &amp; Conditions</div>{{ doc.terms }}</div>{% endif %}

  <div class="inceptia-footer">
    <div class="inceptia-sign">Prepared By</div>
    <div class="inceptia-sign">Authorized Signatory</div>
  </div>
</div>
"""

QUOTATION_HTML = """
<div class="inceptia-pf">
  <div class="inceptia-header">
    <div class="inceptia-brand">
      <h2>{{ doc.company }}</h2>
      <p>INCEPTIA ERP &bull; Commercial Proposal</p>
    </div>
    <div class="inceptia-doc-title">
      <h1>Quotation</h1>
      <div class="doc-meta">
        <strong>No:</strong> {{ doc.name }}<br>
        <strong>Date:</strong> {{ doc.get_formatted("transaction_date") }}<br>
        {% if doc.valid_till %}<strong>Valid Till:</strong> {{ doc.get_formatted("valid_till") }}{% endif %}
      </div>
    </div>
  </div>

  <table class="inceptia-grid">
    <tr>
      <td>
        <div class="inceptia-label">Prepared For</div>
        <strong>{{ doc.customer_name or doc.party_name }}</strong><br>
        {% if doc.address_display %}{{ doc.address_display }}{% endif %}
      </td>
      <td>
        <div class="inceptia-label">Quote Summary</div>
        <strong>Status:</strong> {{ doc.status }}<br>
        <strong>Currency:</strong> {{ doc.currency }}<br>
        <strong>Order Type:</strong> {{ doc.order_type }}
      </td>
    </tr>
  </table>

  <table class="inceptia-table">
    <thead>
      <tr>
        <th style="width: 6%;">#</th>
        <th style="width: 44%;">Item &amp; Description</th>
        <th class="text-right" style="width: 12%;">Qty</th>
        <th class="text-right" style="width: 18%;">Rate</th>
        <th class="text-right" style="width: 20%;">Amount</th>
      </tr>
    </thead>
    <tbody>
      {% for item in doc.items %}
      <tr>
        <td>{{ loop.index }}</td>
        <td><strong>{{ item.item_name or item.item_code }}</strong></td>
        <td class="text-right">{{ item.get_formatted("qty") }} {{ item.uom or "" }}</td>
        <td class="text-right">{{ item.get_formatted("rate") }}</td>
        <td class="text-right">{{ item.get_formatted("amount") }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>

  <table class="inceptia-totals">
    <tr><td>Net Total</td><td style="text-align:right;">{{ doc.get_formatted("net_total") }}</td></tr>
    {% for tax in doc.taxes %}
    <tr><td>{{ tax.description }}</td><td style="text-align:right;">{{ tax.get_formatted("tax_amount") }}</td></tr>
    {% endfor %}
    <tr class="grand"><td>Grand Total</td><td style="text-align:right;">{{ doc.get_formatted("grand_total") }}</td></tr>
  </table>

  <div class="inceptia-footer">
    <div class="inceptia-sign">Sales Representative</div>
    <div class="inceptia-sign">Customer Acceptance</div>
  </div>
</div>
"""

PURCHASE_ORDER_HTML = """
<div class="inceptia-pf">
  <div class="inceptia-header">
    <div class="inceptia-brand">
      <h2>{{ doc.company }}</h2>
      <p>INCEPTIA ERP &bull; Procurement</p>
    </div>
    <div class="inceptia-doc-title">
      <h1>Purchase Order</h1>
      <div class="doc-meta">
        <strong>PO No:</strong> {{ doc.name }}<br>
        <strong>Date:</strong> {{ doc.get_formatted("transaction_date") }}<br>
        {% if doc.schedule_date %}<strong>Required By:</strong> {{ doc.get_formatted("schedule_date") }}{% endif %}
      </div>
    </div>
  </div>

  <table class="inceptia-grid">
    <tr>
      <td>
        <div class="inceptia-label">Supplier</div>
        <strong>{{ doc.supplier_name or doc.supplier }}</strong><br>
        {% if doc.address_display %}{{ doc.address_display }}{% endif %}
      </td>
      <td>
        <div class="inceptia-label">Order Info</div>
        <strong>Status:</strong> {{ doc.status }}<br>
        <strong>Currency:</strong> {{ doc.currency }}<br>
        {% if doc.cost_center %}<strong>Cost Center:</strong> {{ doc.cost_center }}{% endif %}
      </td>
    </tr>
  </table>

  <table class="inceptia-table">
    <thead>
      <tr>
        <th style="width: 6%;">#</th>
        <th style="width: 44%;">Item</th>
        <th class="text-right" style="width: 12%;">Qty</th>
        <th class="text-right" style="width: 18%;">Rate</th>
        <th class="text-right" style="width: 20%;">Amount</th>
      </tr>
    </thead>
    <tbody>
      {% for item in doc.items %}
      <tr>
        <td>{{ loop.index }}</td>
        <td><strong>{{ item.item_name or item.item_code }}</strong></td>
        <td class="text-right">{{ item.get_formatted("qty") }} {{ item.uom or "" }}</td>
        <td class="text-right">{{ item.get_formatted("rate") }}</td>
        <td class="text-right">{{ item.get_formatted("amount") }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>

  <table class="inceptia-totals">
    <tr><td>Net Total</td><td style="text-align:right;">{{ doc.get_formatted("net_total") }}</td></tr>
    {% for tax in doc.taxes %}
    <tr><td>{{ tax.description }}</td><td style="text-align:right;">{{ tax.get_formatted("tax_amount") }}</td></tr>
    {% endfor %}
    <tr class="grand"><td>Grand Total</td><td style="text-align:right;">{{ doc.get_formatted("grand_total") }}</td></tr>
  </table>

  <div class="inceptia-footer">
    <div class="inceptia-sign">Procurement Officer</div>
    <div class="inceptia-sign">Approved By</div>
  </div>
</div>
"""

OPEX_VOUCHER_HTML = """
<div class="inceptia-pf">
  <div class="inceptia-header">
    <div class="inceptia-brand">
      <h2>{{ doc.company }}</h2>
      <p>INCEPTIA ERP &bull; Payment &amp; Expense Voucher</p>
    </div>
    <div class="inceptia-doc-title">
      <h1>Expense Voucher</h1>
      <div class="doc-meta">
        <strong>Voucher No:</strong> {{ doc.name }}<br>
        <strong>Posting Date:</strong> {{ doc.get_formatted("posting_date") }}<br>
        <strong>Mode:</strong> {{ "Petty Cash" if doc.is_petty_cash else "Cash / Bank" }}
      </div>
    </div>
  </div>

  <table class="inceptia-grid">
    <tr>
      <td>
        <div class="inceptia-label">Payee &amp; Category</div>
        <strong>Paid To:</strong> {{ doc.paid_to }}<br>
        <strong>Category:</strong> {{ doc.expense_category }}{% if doc.expense_subcategory %} / {{ doc.expense_subcategory }}{% endif %}<br>
        {% if doc.bill_no %}<strong>Bill / Ref No:</strong> {{ doc.bill_no }}{% endif %}
      </td>
      <td>
        <div class="inceptia-label">Accounting</div>
        <strong>Expense Account:</strong> {{ doc.expense_account }}<br>
        <strong>Payment Account:</strong> {{ doc.payment_account }}<br>
        <strong>Cost Center:</strong> {{ doc.cost_center }}
      </td>
    </tr>
  </table>

  <table class="inceptia-table">
    <thead>
      <tr>
        <th style="width: 70%;">Particulars / Remarks</th>
        <th class="text-right" style="width: 30%;">Amount</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>{{ doc.remarks or doc.expense_category }}</td>
        <td class="text-right"><strong>{{ doc.get_formatted("amount") }}</strong></td>
      </tr>
    </tbody>
  </table>

  <div class="inceptia-footer">
    <div class="inceptia-sign">Prepared By</div>
    <div class="inceptia-sign">Received By</div>
    <div class="inceptia-sign">Approved By</div>
  </div>
</div>
"""

SALARY_SLIP_HTML = """
<div class="inceptia-pf">
  <div class="inceptia-header">
    <div class="inceptia-brand">
      <h2>{{ doc.company }}</h2>
      <p>INCEPTIA ERP &bull; Payroll Statement</p>
    </div>
    <div class="inceptia-doc-title">
      <h1>Salary Slip</h1>
      <div class="doc-meta">
        <strong>Slip No:</strong> {{ doc.name }}<br>
        <strong>Period:</strong> {{ doc.get_formatted("start_date") }} to {{ doc.get_formatted("end_date") }}
      </div>
    </div>
  </div>

  <table class="inceptia-grid">
    <tr>
      <td>
        <div class="inceptia-label">Employee</div>
        <strong>{{ doc.employee_name }}</strong> ({{ doc.employee }})<br>
        {% if doc.department %}<strong>Department:</strong> {{ doc.department }}<br>{% endif %}
        {% if doc.designation %}<strong>Designation:</strong> {{ doc.designation }}{% endif %}
      </td>
      <td>
        <div class="inceptia-label">Attendance &amp; Pay</div>
        <strong>Working Days:</strong> {{ doc.total_working_days }}<br>
        <strong>Payment Days:</strong> {{ doc.payment_days }}<br>
        <strong>Currency:</strong> {{ doc.currency }}
      </td>
    </tr>
  </table>

  <table class="inceptia-table">
    <thead>
      <tr>
        <th style="width: 50%;">Earnings</th>
        <th class="text-right" style="width: 50%;">Amount</th>
      </tr>
    </thead>
    <tbody>
      {% for e in doc.earnings %}
      <tr><td>{{ e.salary_component }}</td><td class="text-right">{{ e.get_formatted("amount") }}</td></tr>
      {% endfor %}
      <tr><td><strong>Gross Pay</strong></td><td class="text-right"><strong>{{ doc.get_formatted("gross_pay") }}</strong></td></tr>
    </tbody>
  </table>

  <table class="inceptia-table">
    <thead>
      <tr>
        <th style="width: 50%;">Deductions</th>
        <th class="text-right" style="width: 50%;">Amount</th>
      </tr>
    </thead>
    <tbody>
      {% for d in doc.deductions %}
      <tr><td>{{ d.salary_component }}</td><td class="text-right">{{ d.get_formatted("amount") }}</td></tr>
      {% endfor %}
      <tr><td><strong>Total Deduction</strong></td><td class="text-right"><strong>{{ doc.get_formatted("total_deduction") }}</strong></td></tr>
    </tbody>
  </table>

  <table class="inceptia-totals">
    <tr class="grand"><td>Net Pay</td><td style="text-align:right;">{{ doc.get_formatted("net_pay") }}</td></tr>
  </table>

  <div class="inceptia-footer">
    <div class="inceptia-sign">HR &amp; Payroll</div>
    <div class="inceptia-sign">Authorized Signatory</div>
  </div>
</div>
"""


TENDER_SUMMARY_HTML = """
<div class="inceptia-pf">
  <div class="inceptia-header">
    <div class="inceptia-brand">
      <h2>{{ doc.company }}</h2>
      <p>INCEPTIA ERP &bull; Tender Dossier &amp; Summary</p>
    </div>
    <div class="inceptia-doc-title">
      <h1>Tender Summary</h1>
      <div class="doc-meta">
        <strong>ID:</strong> {{ doc.name }}<br>
        <strong>Ref:</strong> {{ doc.tender_reference or "-" }}<br>
        <strong>Status:</strong> {{ doc.status }}{% if doc.workflow_state %} ({{ doc.workflow_state }}){% endif %}
      </div>
    </div>
  </div>

  <table class="inceptia-grid">
    <tr>
      <td>
        <div class="inceptia-label">Tender Overview</div>
        <strong>Title:</strong> {{ doc.tender_title }}<br>
        <strong>Type:</strong> {{ doc.tender_type }}<br>
        <strong>Method:</strong> {{ doc.tender_method or "-" }}<br>
        {% if doc.customer %}<strong>Customer / Entity:</strong> {{ doc.customer }}<br>{% endif %}
        {% if doc.awarded_supplier %}<strong>Awarded Supplier:</strong> {{ doc.awarded_supplier }}{% endif %}
      </td>
      <td>
        <div class="inceptia-label">Schedule &amp; Valuation</div>
        <strong>Submission Deadline:</strong> {{ doc.get_formatted("submission_deadline") or "-" }}<br>
        <strong>Opening Date:</strong> {{ doc.get_formatted("opening_date") or "-" }}<br>
        <strong>Estimated Value:</strong> {{ doc.get_formatted("estimated_value") }}<br>
        <strong>Quoted Value:</strong> {{ doc.get_formatted("quoted_value") }}
      </td>
    </tr>
  </table>

  {% if doc.boq_items %}
  <div class="inceptia-label" style="margin-bottom:4px;">Bill of Quantities (BOQ)</div>
  <table class="inceptia-table">
    <thead>
      <tr>
        <th style="width:6%;">#</th>
        <th style="width:42%;">Item &amp; Specification</th>
        <th class="text-right" style="width:12%;">Qty</th>
        <th class="text-right" style="width:20%;">Quoted Rate</th>
        <th class="text-right" style="width:20%;">Amount</th>
      </tr>
    </thead>
    <tbody>
      {% for item in doc.boq_items %}
      <tr>
        <td>{{ loop.index }}</td>
        <td><strong>{{ item.item_name or item.item_code }}</strong>{% if item.description %}<br><span style="color:#64748b;">{{ item.description }}</span>{% endif %}</td>
        <td class="text-right">{{ item.get_formatted("qty") }} {{ item.uom or "" }}</td>
        <td class="text-right">{{ item.get_formatted("quoted_rate") or item.get_formatted("estimated_rate") }}</td>
        <td class="text-right">{{ item.get_formatted("amount") }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
  {% endif %}

  {% if doc.security_deposits %}
  <div class="inceptia-label" style="margin-bottom:4px;">Tender Security / EMD / Performance Guarantee</div>
  <table class="inceptia-table">
    <thead>
      <tr>
        <th>Type</th>
        <th>Mode</th>
        <th>Bank &amp; Instrument No</th>
        <th class="text-right">Amount</th>
        <th>Expiry Date</th>
        <th>Status</th>
      </tr>
    </thead>
    <tbody>
      {% for sec in doc.security_deposits %}
      <tr>
        <td>{{ sec.security_type }}</td>
        <td>{{ sec.mode }}</td>
        <td>{{ sec.bank_name or "-" }} / {{ sec.instrument_no or "-" }}</td>
        <td class="text-right">{{ sec.get_formatted("amount") }}</td>
        <td>{{ sec.get_formatted("expiry_date") or "-" }}</td>
        <td>{{ sec.release_status }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
  {% endif %}

  {% if doc.document_checklist %}
  <div class="inceptia-label" style="margin-bottom:4px;">Compliance Document Checklist</div>
  <table class="inceptia-table">
    <thead>
      <tr>
        <th style="width:6%;">#</th>
        <th style="width:54%;">Document</th>
        <th style="width:20%;">Mandatory</th>
        <th style="width:20%;">Status</th>
      </tr>
    </thead>
    <tbody>
      {% for d in doc.document_checklist %}
      <tr>
        <td>{{ loop.index }}</td>
        <td>{{ d.document_name }}</td>
        <td>{{ "Yes" if d.is_mandatory else "No" }}</td>
        <td>{{ d.status }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
  {% endif %}

  <div class="inceptia-footer">
    <div class="inceptia-sign">Bid Manager</div>
    <div class="inceptia-sign">Accounts / Finance</div>
    <div class="inceptia-sign">Authorized Signatory</div>
  </div>
</div>
"""

TENDER_CS_HTML = """
<div class="inceptia-pf">
  <div class="inceptia-header">
    <div class="inceptia-brand">
      <h2>{{ doc.company }}</h2>
      <p>INCEPTIA ERP &bull; Procurement Evaluation</p>
    </div>
    <div class="inceptia-doc-title">
      <h1>Comparative Statement</h1>
      <div class="doc-meta">
        <strong>Tender:</strong> {{ doc.name }}<br>
        <strong>Ref:</strong> {{ doc.tender_reference or "-" }}<br>
        <strong>Method:</strong> {{ doc.tender_method or "-" }}
      </div>
    </div>
  </div>

  <table class="inceptia-grid">
    <tr>
      <td>
        <div class="inceptia-label">Tender Scope</div>
        <strong>{{ doc.tender_title }}</strong><br>
        <strong>Department:</strong> {{ doc.department or "-" }}<br>
        <strong>Estimated Budget:</strong> {{ doc.get_formatted("estimated_value") }}
      </td>
      <td>
        <div class="inceptia-label">Award Recommendation</div>
        <strong>Status:</strong> {{ doc.status }}<br>
        <strong>Awarded Supplier:</strong> {{ doc.awarded_supplier or "Pending Selection" }}<br>
        <strong>Opening Date:</strong> {{ doc.get_formatted("opening_date") or "-" }}
      </td>
    </tr>
  </table>

  <div class="inceptia-label" style="margin-bottom:4px;">Vendor Bid Comparison &amp; Ranking</div>
  <table class="inceptia-table">
    <thead>
      <tr>
        <th style="width:8%;">Rank</th>
        <th style="width:26%;">Supplier</th>
        <th class="text-right" style="width:12%;">Tech Score</th>
        <th style="width:11%;">Qualified</th>
        <th class="text-right" style="width:17%;">Quoted Amount</th>
        <th class="text-right" style="width:10%;">Delivery</th>
        <th style="width:16%;">Recommendation</th>
      </tr>
    </thead>
    <tbody>
      {% for bid in doc.vendor_bids | sort(attribute="rank") %}
      <tr{% if bid.is_selected %} style="background:#ecfdf5;font-weight:600;"{% endif %}>
        <td>{% if bid.rank %}L{{ bid.rank }}{% else %}-{% endif %}</td>
        <td>{{ bid.supplier }}{% if bid.remarks %}<br><span style="color:#64748b;font-weight:400;">{{ bid.remarks }}</span>{% endif %}</td>
        <td class="text-right">{{ bid.technical_score or 0 }}</td>
        <td>{{ "Yes" if bid.is_technically_qualified else "No" }}</td>
        <td class="text-right">{{ bid.get_formatted("quoted_amount") }}</td>
        <td class="text-right">{{ bid.delivery_days or "-" }} d</td>
        <td>{% if bid.is_selected %}SELECTED{% elif bid.is_technically_qualified %}Qualified{% else %}Disqualified{% endif %}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>

  <div class="inceptia-footer">
    <div class="inceptia-sign">Procurement Officer</div>
    <div class="inceptia-sign">Technical Committee</div>
    <div class="inceptia-sign">Managing Director</div>
  </div>
</div>
"""


def setup_inceptia_print_formats():
	"""Create Inceptia Letterhead and default commercial Print Formats."""
	if not frappe.db.exists("Letter Head", "Inceptia Official Letterhead"):
		frappe.get_doc(
			{
				"doctype": "Letter Head",
				"letter_head_name": "Inceptia Official Letterhead",
				"is_default": 1,
				"source": "HTML",
				"content": (
					"<div style='border-bottom:2px solid #0f172a;padding-bottom:6px;margin-bottom:8px;'>"
					"<strong style='font-size:15px;color:#0f172a;'>Inceptia Technologies Limited</strong>"
					"<span style='float:right;font-size:11px;color:#64748b;'>INCEPTIA ERP</span>"
					"</div>"
				),
				"footer": (
					"<div style='border-top:1px solid #cbd5e1;padding-top:4px;font-size:10px;color:#64748b;text-align:center;'>"
					"Inceptia Technologies Limited &bull; Generated via INCEPTIA ERP"
					"</div>"
				),
			}
		).insert(ignore_permissions=True)

	formats = [
		("Inceptia Tax Invoice", "Sales Invoice", SALES_INVOICE_HTML),
		("Inceptia Quotation", "Quotation", QUOTATION_HTML),
		("Inceptia Purchase Order", "Purchase Order", PURCHASE_ORDER_HTML),
		("Inceptia Expense Voucher", "Operational Expense Entry", OPEX_VOUCHER_HTML),
		("Inceptia Salary Slip", "Salary Slip", SALARY_SLIP_HTML),
		("Inceptia Tender Comparative Statement", "Tender", TENDER_CS_HTML),
		("Inceptia Tender Summary", "Tender", TENDER_SUMMARY_HTML),
	]

	for pf_name, doctype, html in formats:
		if frappe.db.exists("Print Format", pf_name):
			doc = frappe.get_doc("Print Format", pf_name)
			doc.html = html
			doc.css = BASE_CSS
			doc.save(ignore_permissions=True)
		else:
			frappe.get_doc(
				{
					"doctype": "Print Format",
					"name": pf_name,
					"doc_type": doctype,
					"module": "Inceptia ERP",
					"standard": "No",
					"custom_format": 1,
					"print_format_type": "Jinja",
					"html": html,
					"css": BASE_CSS,
				}
			).insert(ignore_permissions=True)

		frappe.make_property_setter(
			{
				"doctype": doctype,
				"property": "default_print_format",
				"property_type": "Data",
				"value": pf_name,
				"doctype_or_field": "DocType",
			}
		)

	frappe.db.commit()
