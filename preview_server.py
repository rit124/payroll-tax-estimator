"""Standalone stdlib web preview wrapper for ecommerce_discount_mvp."""

import html
import io
import os
import sys
from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

# Ensure ecommerce_discount_mvp modules are importable
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MVP_DIR = os.path.join(BASE_DIR, "ecommerce_discount_mvp")
if MVP_DIR not in sys.path:
    sys.path.insert(0, MVP_DIR)

from data.catalog import CATALOG, DISCOUNT_CONFIG  # noqa: E402
from core.cart import (  # noqa: E402
    add_item,
    remove_item,
    calculate_cart_summary,
)

CART = []
LAST_MESSAGE = ""


def run_cart_action(action_fn, *args):
    """Run a core.cart function and capture its printed status message."""
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        action_fn(*args)
    return buffer.getvalue().strip()


def render_page(message=""):
    """Render the responsive HTML preview page for external devices."""
    catalog_rows = []
    for product_id, item in CATALOG.items():
        pid_esc = html.escape(product_id)
        name_esc = html.escape(item["name"])
        cat_esc = html.escape(item["category"])
        catalog_rows.append(
            f"""
            <tr>
              <td><code>{pid_esc}</code></td>
              <td>{name_esc}</td>
              <td>{cat_esc}</td>
              <td class="num">Rs. {item['price']:.2f}</td>
              <td>
                <form method="POST" action="/add" class="inline-form">
                  <input type="hidden" name="product_id" value="{pid_esc}">
                  <input type="number" name="qty" value="1" min="1" max="99" aria-label="Quantity">
                  <button type="submit" class="btn">Add</button>
                </form>
              </td>
            </tr>
            """
        )

    cart_rows = []
    for item in CART:
        pid = item["product_id"]
        qty = item["quantity"]
        product = CATALOG[pid]
        line_total = product["price"] * qty
        pid_esc = html.escape(pid)
        name_esc = html.escape(product["name"])
        cart_rows.append(
            f"""
            <tr>
              <td><code>{pid_esc}</code></td>
              <td>{name_esc}</td>
              <td class="num">Rs. {product['price']:.2f}</td>
              <td class="num">{qty}</td>
              <td class="num">Rs. {line_total:.2f}</td>
              <td>
                <form method="POST" action="/remove" class="inline-form">
                  <input type="hidden" name="product_id" value="{pid_esc}">
                  <input type="number" name="qty" value="1" min="1" max="{qty}" aria-label="Remove quantity">
                  <button type="submit" class="btn btn-danger">Remove</button>
                </form>
              </td>
            </tr>
            """
        )

    summary = calculate_cart_summary(CART, CATALOG, DISCOUNT_CONFIG)
    low_limit, high_limit = DISCOUNT_CONFIG["tier_thresholds"]
    low_rate, mid_rate, high_rate = DISCOUNT_CONFIG["tier_rates"]
    max_cap = DISCOUNT_CONFIG["max_discount_limit"]

    msg_html = f'<div class="alert">{html.escape(message)}</div>' if message else ""

    if cart_rows:
        cart_section = f"""
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Product</th>
                <th class="num">Price</th>
                <th class="num">Qty</th>
                <th class="num">Total</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {''.join(cart_rows)}
            </tbody>
          </table>
        </div>
        <div class="summary">
          <div><span>Subtotal</span><strong>Rs. {summary['subtotal']:.2f}</strong></div>
          <div><span>Discount ({summary['discount_percentage']}%)</span><strong>-Rs. {summary['discount_amount']:.2f}</strong></div>
          <div class="final"><span>Final Payable Amount</span><strong>Rs. {summary['final_total']:.2f}</strong></div>
        </div>
        <form method="POST" action="/clear" style="margin-top: 12px;">
          <button type="submit" class="btn btn-secondary">Clear Cart</button>
        </form>
        """
    else:
        cart_section = '<p class="empty">Your cart is empty. Add products from the catalog above.</p>'

    cap_text = f"Max discount cap: Rs. {max_cap:.2f}" if max_cap is not None else "No discount cap"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>E-Commerce Discount Engine</title>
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
    .container {{ max-width: 920px; margin: 0 auto; }}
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
      background: #0c4a6e;
      border: 1px solid #0284c7;
      color: #e0f2fe;
      padding: 10px 12px;
      border-radius: 8px;
      margin-bottom: 14px;
    }}
    .table-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; min-width: 560px; }}
    th, td {{ padding: 10px 8px; border-bottom: 1px solid #334155; text-align: left; }}
    th {{ color: #94a3b8; font-size: 0.85rem; text-transform: uppercase; }}
    .num {{ text-align: right; white-space: nowrap; }}
    .inline-form {{ display: flex; gap: 6px; align-items: center; }}
    input[type="number"] {{
      width: 58px;
      padding: 6px;
      border-radius: 6px;
      border: 1px solid #475569;
      background: #0f172a;
      color: #f8fafc;
    }}
    .btn {{
      padding: 6px 12px;
      border: 0;
      border-radius: 6px;
      background: #2563eb;
      color: #fff;
      font-weight: 600;
      cursor: pointer;
    }}
    .btn-danger {{ background: #dc2626; }}
    .btn-secondary {{ background: #475569; }}
    .summary {{
      margin-top: 14px;
      padding-top: 12px;
      border-top: 1px solid #334155;
      display: grid;
      gap: 8px;
    }}
    .summary div {{ display: flex; justify-content: space-between; }}
    .summary .final {{ font-size: 1.12rem; color: #38bdf8; border-top: 1px dashed #475569; padding-top: 8px; }}
    .empty {{ color: #94a3b8; margin: 0; }}
    .rules {{ font-size: 0.88rem; color: #cbd5e1; display: flex; flex-wrap: wrap; gap: 12px; }}
    .pill {{ background: #0f172a; border: 1px solid #334155; padding: 4px 10px; border-radius: 999px; }}
  </style>
</head>
<body>
  <div class="container">
    <h1>E-Commerce Discount Engine</h1>
    <div class="sub">External device preview powered by <code>ecommerce_discount_mvp</code></div>
    {msg_html}
    <div class="card">
      <h2>Discount Rules</h2>
      <div class="rules">
        <span class="pill">&lt; Rs. {low_limit:.0f}: {low_rate}% off</span>
        <span class="pill">Rs. {low_limit:.0f} - Rs. {high_limit:.0f}: {mid_rate}% off</span>
        <span class="pill">&gt; Rs. {high_limit:.0f}: {high_rate}% off</span>
        <span class="pill">{html.escape(cap_text)}</span>
      </div>
    </div>

    <div class="card">
      <h2>Product Catalog</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Product Name</th>
              <th>Category</th>
              <th class="num">Price</th>
              <th>Add</th>
            </tr>
          </thead>
          <tbody>
            {''.join(catalog_rows)}
          </tbody>
        </table>
      </div>
    </div>

    <div class="card">
      <h2>Shopping Cart &amp; Discount Summary</h2>
      {cart_section}
    </div>
  </div>
</body>
</html>
"""


class PreviewHandler(BaseHTTPRequestHandler):
    """Serve the HTML preview and handle cart actions."""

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

    def _redirect_home(self):
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

    def do_GET(self):
        if self.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        global LAST_MESSAGE
        msg = LAST_MESSAGE
        LAST_MESSAGE = ""
        self._send_html(render_page(msg))

    def do_POST(self):
        global LAST_MESSAGE
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        form = parse_qs(raw)

        product_id = form.get("product_id", [""])[0].strip().upper()
        qty_raw = form.get("qty", ["0"])[0].strip()
        qty = int(qty_raw) if qty_raw.isdigit() else 0

        if self.path == "/add":
            LAST_MESSAGE = run_cart_action(add_item, CART, CATALOG, product_id, qty)
        elif self.path == "/remove":
            LAST_MESSAGE = run_cart_action(remove_item, CART, product_id, qty)
        elif self.path == "/clear":
            CART.clear()
            LAST_MESSAGE = "Cleared all items from the cart."
        else:
            LAST_MESSAGE = "Unknown action."

        self._redirect_home()


def main():
    host = os.environ.get("PREVIEW_HOST", "127.0.0.1")
    port = int(os.environ.get("PREVIEW_PORT", "8765"))
    server = ThreadingHTTPServer((host, port), PreviewHandler)
    print(f"Preview server listening on http://{host}:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
