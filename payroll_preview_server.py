"""Standalone stdlib web preview wrapper for payroll_tax_mvp."""

import html
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

# Ensure payroll_tax_mvp modules are importable
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MVP_DIR = os.path.join(BASE_DIR, "payroll_tax_mvp")
if MVP_DIR not in sys.path:
    sys.path.insert(0, MVP_DIR)

from core.payroll import build_payroll_record, calculate_payroll_summary  # noqa: E402
from data.employees import EMPLOYEES, TAX_CONFIG  # noqa: E402


def render_page(selected_id="", error_message=""):
    """Render the responsive HTML preview page for external devices."""
    summaries = calculate_payroll_summary(EMPLOYEES, TAX_CONFIG)

    employee_options = []
    employee_rows = []
    for record in summaries:
        emp_id = html.escape(record["employee_id"])
        name = html.escape(record["name"])
        dept = html.escape(record["department"])
        category = html.escape(record["salary_category"])
        selected_attr = " selected" if record["employee_id"] == selected_id else ""
        employee_options.append(f'<option value="{emp_id}"{selected_attr}>{emp_id} - {name}</option>')
        employee_rows.append(
            f"""
            <tr>
              <td><code>{emp_id}</code></td>
              <td>{name}</td>
              <td>{dept}</td>
              <td class="num">₹{record['monthly_salary']:,.2f}</td>
              <td class="num">₹{record['annual_salary']:,.2f}</td>
              <td class="num">₹{record['estimated_tax']:,.2f}</td>
              <td class="num">₹{record['net_annual_salary']:,.2f}</td>
              <td><span class="badge">{category}</span></td>
            </tr>
            """
        )

    individual_html = ""
    if error_message:
        individual_html = f'<div class="alert">{html.escape(error_message)}</div>'
    elif selected_id in EMPLOYEES:
        rec = build_payroll_record(selected_id, EMPLOYEES[selected_id], TAX_CONFIG)
        individual_html = f"""
        <div class="summary">
          <div><span>Employee ID</span><strong>{html.escape(rec['employee_id'])}</strong></div>
          <div><span>Name</span><strong>{html.escape(rec['name'])}</strong></div>
          <div><span>Department</span><strong>{html.escape(rec['department'])}</strong></div>
          <div><span>Monthly Salary</span><strong>₹{rec['monthly_salary']:,.2f}</strong></div>
          <div><span>Annual Salary</span><strong>₹{rec['annual_salary']:,.2f}</strong></div>
          <div><span>Estimated Tax</span><strong>₹{rec['estimated_tax']:,.2f}</strong></div>
          <div class="final"><span>Net Annual Salary</span><strong>₹{rec['net_annual_salary']:,.2f}</strong></div>
          <div><span>Salary Category</span><strong>{html.escape(rec['salary_category'])}</strong></div>
        </div>
        """

    tax_label = html.escape(TAX_CONFIG["label"])
    tax_pct = TAX_CONFIG["rate"] * 100

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Corporate Payroll Tax Estimator</title>
  <style>
    :root {{ color-scheme: light dark; }}
    body {{
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      margin: 0;
      padding: 16px;
      background: #0f172a;
      color: #e2e8f0;
      line-height: 1.45;
    }}
    .container {{ max-width: 980px; margin: 0 auto; }}
    h1 {{ font-size: 1.5rem; margin: 0 0 6px; }}
    .sub {{ color: #94a3b8; font-size: 0.92rem; margin-bottom: 16px; }}
    .card {{
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 12px;
      padding: 16px;
      margin-bottom: 16px;
    }}
    .card h2 {{ margin: 0 0 12px; font-size: 1.15rem; }}
    .alert {{
      background: #7f1d1d;
      border: 1px solid #ef4444;
      color: #fee2e2;
      padding: 10px 12px;
      border-radius: 8px;
      margin-top: 12px;
    }}
    .rules {{ font-size: 0.88rem; color: #cbd5e1; display: flex; flex-wrap: wrap; gap: 10px; }}
    .pill, .badge {{
      background: #0f172a;
      border: 1px solid #334155;
      padding: 4px 10px;
      border-radius: 999px;
      white-space: nowrap;
      font-size: 0.84rem;
    }}
    .lookup-form {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
    select, input[type="text"] {{
      padding: 8px 10px;
      border-radius: 6px;
      border: 1px solid #475569;
      background: #0f172a;
      color: #f8fafc;
      font-size: 0.95rem;
    }}
    .btn {{
      padding: 8px 14px;
      border: 0;
      border-radius: 6px;
      background: #2563eb;
      color: #fff;
      font-weight: 600;
      cursor: pointer;
    }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; min-width: 700px; }}
    th, td {{ padding: 10px 8px; border-bottom: 1px solid #334155; text-align: left; }}
    th {{ color: #94a3b8; font-size: 0.82rem; text-transform: uppercase; }}
    .num {{ text-align: right; white-space: nowrap; }}
    .summary {{
      margin-top: 14px;
      padding-top: 12px;
      border-top: 1px solid #334155;
      display: grid;
      gap: 8px;
    }}
    .summary div {{ display: flex; justify-content: space-between; }}
    .summary .final {{
      font-size: 1.1rem;
      color: #38bdf8;
      border-top: 1px dashed #475569;
      padding-top: 8px;
    }}
  </style>
</head>
<body>
  <div class="container">
    <h1>Corporate Payroll Tax Estimator</h1>
    <div class="sub">External device preview powered by <code>payroll_tax_mvp</code></div>

    <div class="card">
      <h2>Illustrative Tax &amp; Salary Tier Rules</h2>
      <div class="rules">
        <span class="pill">Tax Rate: {tax_pct:.0f}%</span>
        <span class="pill">{tax_label}</span>
        <span class="pill">Low Salary: &lt; ₹48,000/yr</span>
        <span class="pill">Medium Salary: ₹48,000 - ₹95,999/yr</span>
        <span class="pill">High Salary: &ge; ₹96,000/yr</span>
      </div>
    </div>

    <div class="card">
      <h2>Calculate Individual Payroll</h2>
      <form method="GET" action="/" class="lookup-form">
        <select name="employee_id" aria-label="Select employee">
          <option value="">-- Choose Employee --</option>
          {''.join(employee_options)}
        </select>
        <input type="text" name="custom_id" placeholder="Or enter ID (e.g. E101)" value="">
        <button type="submit" class="btn">Calculate</button>
      </form>
      {individual_html}
    </div>

    <div class="card">
      <h2>All Employee Payroll Summaries</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Department</th>
              <th class="num">Monthly</th>
              <th class="num">Annual</th>
              <th class="num">Est. Tax</th>
              <th class="num">Net Annual</th>
              <th>Category</th>
            </tr>
          </thead>
          <tbody>
            {''.join(employee_rows)}
          </tbody>
        </table>
      </div>
    </div>
  </div>
</body>
</html>
"""


class PayrollPreviewHandler(BaseHTTPRequestHandler):
    """Serve the HTML preview for payroll_tax_mvp."""

    def log_message(self, format, *args):
        """Suppress noisy per-request stderr logs."""
        return

    def _send_html(self, body, status=200):
        encoded = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return

        query = self.path.split("?", 1)[1] if "?" in self.path else ""
        params = parse_qs(query)
        custom_id = params.get("custom_id", [""])[0].strip().upper()
        dropdown_id = params.get("employee_id", [""])[0].strip().upper()
        selected_id = custom_id or dropdown_id

        error_message = ""
        if selected_id and selected_id not in EMPLOYEES:
            error_message = f"Invalid Employee ID '{selected_id}'. Please choose a valid ID."

        self._send_html(render_page(selected_id=selected_id, error_message=error_message))


def main():
    host = os.environ.get("PREVIEW_HOST", "127.0.0.1")
    port = int(os.environ.get("PREVIEW_PORT", "8766"))
    server = ThreadingHTTPServer((host, port), PayrollPreviewHandler)
    print(f"Payroll preview server listening on http://{host}:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
