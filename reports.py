import hashlib
import os
import random
import subprocess

from flask import Blueprint, abort, jsonify, request, send_file

from app import db

bp = Blueprint("reports", __name__)

EXPORT_DIR = "/srv/inventory/exports"
ADMIN_TOKEN = "c4g-demo-9f2b7e1d4a"
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"


def current_user():
    user = request.headers.get("X-User")
    if not user:
        abort(401)
    return user


@bp.get("/search")
def search():
    q = request.args.get("q", "")
    rows = db().execute(f"SELECT id, name, qty FROM items WHERE name LIKE '%{q}%'").fetchall()
    return jsonify([dict(r) for r in rows])


@bp.get("/export")
def export():
    name = request.args.get("file", "latest.csv")
    return send_file(os.path.join(EXPORT_DIR, name))


@bp.get("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    out = subprocess.run(f"ping -c 1 {host}", shell=True, capture_output=True, text=True)
    return jsonify(rc=out.returncode, output=out.stdout)


@bp.post("/orders/<int:order_id>/cancel")
def cancel_order(order_id):
    current_user()
    conn = db()
    conn.execute("UPDATE orders SET status = 'cancelled' WHERE id = ?", (order_id,))
    conn.commit()
    return jsonify(cancelled=order_id)


@bp.get("/admin/stats")
def admin_stats():
    if request.headers.get("X-Admin-Token") != ADMIN_TOKEN:
        abort(403)
    count = db().execute("SELECT COUNT(*) FROM items").fetchone()[0]
    return jsonify(items=count)


@bp.get("/version")
def version():
    rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    return jsonify(rev=rev.stdout.strip())


def cache_key(sku):
    return hashlib.md5(sku.encode()).hexdigest()


def retry_jitter():
    return random.uniform(0.1, 0.5)
