"""A stand-in merchant website. Its *server* holds the RIVISOR credentials; the browser never sees them.

Run (from backend/):  .venv\\Scripts\\python -m uvicorn --app-dir ../demo_merchant app:app --port 8001
"""
import html
import os
import time

import httpx
from urllib.parse import parse_qs

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse

RIVISOR_API = os.getenv("RIVISOR_API", "http://localhost:8000")
# Where the shopper's browser reaches the try-on path. With the custom-path proxy (deploy/nginx.conf)
# this is the merchant's own origin, e.g. http://localhost:8080.
TRYON_ORIGIN = os.getenv("TRYON_ORIGIN", "http://localhost:8000")
CLIENT_ID = os.getenv("RIVISOR_CLIENT_ID", "cli_demo_fashion")
CLIENT_SECRET = os.getenv("RIVISOR_CLIENT_SECRET", "dev-secret-demo-fashion-change-me")  # dev seed value

app = FastAPI(title="Demo Merchant")
_tok = {"value": None, "exp": 0.0}


def token() -> str:
    if time.time() > _tok["exp"] - 30:
        r = httpx.post(f"{RIVISOR_API}/v1/auth/token", json={"client_id": CLIENT_ID, "client_secret": CLIENT_SECRET})
        r.raise_for_status()
        _tok.update(value=r.json()["access_token"], exp=time.time() + r.json()["expires_in"])
    return _tok["value"]


def rivisor(method: str, path: str, **kw):
    r = httpx.request(method, f"{RIVISOR_API}{path}", headers={"authorization": f"Bearer {token()}"}, **kw)
    r.raise_for_status()
    return r.json()


@app.get("/", response_class=HTMLResponse)
def shop():
    items = rivisor("GET", "/v1/garments", params={"eligible": True})["items"]
    cards = "".join(
        f"""<div class=c><img src="{TRYON_ORIGIN}/try-on/{html.escape(g['image_url'])}"><b>{html.escape(g['name'])}</b>
        <form method=post action=/tryon><input type=hidden name=sku value="{html.escape(g['merchant_product_id'])}">
        <button>Try On</button></form></div>""" for g in items)
    return f"""<!doctype html><title>Demo Fashion</title>
<style>body{{font:14px system-ui;margin:24px}}.g{{display:grid;grid-template-columns:repeat(auto-fill,180px);gap:14px}}
.c{{border:1px solid #ddd;border-radius:8px;padding:8px;display:flex;flex-direction:column;gap:6px}}
img{{width:100%;aspect-ratio:3/4;object-fit:contain;background:#eee}}button{{padding:6px}}</style>
<h1>Demo Fashion <small>(merchant site)</small></h1>
<form method=post action=/tryon><button>Browse catalogue in Try-On (Mode B)</button></form><br>
<div class=g>{cards}</div>"""


@app.post("/tryon")
async def start_tryon(request: Request):
    sku = parse_qs((await request.body()).decode()).get("sku", [""])[0]
    body = {"merchant_product_id": sku} if sku else {}
    s = rivisor("POST", "/v1/tryon/sessions", json=body)
    return RedirectResponse(f"{TRYON_ORIGIN}{s['tryon_path']}", status_code=303)
