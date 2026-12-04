#!/usr/bin/env python3
"""Write assets/qr.svg for the site URL. Needs `pip install qrcode`. Usage: make_qr.py https://…/"""
import sys, pathlib, qrcode
url = sys.argv[1]
q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
q.add_data(url); q.make(fit=True)
m = q.get_matrix(); n = len(m)
d = "".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(m) for x, v in enumerate(row) if v)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" shape-rendering="crispEdges"><path fill="#1C1C1E" d="{d}"/></svg>'
(pathlib.Path(__file__).resolve().parents[1] / "assets/qr.svg").write_text(svg)
print(n, "modules ->", url)
