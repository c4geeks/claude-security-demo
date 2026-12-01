import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)
DB_PATH = "inventory.db"


def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/items/<int:item_id>")
def get_item(item_id):
    row = db().execute("SELECT id, name, qty FROM items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        return jsonify(error="not found"), 404
    return jsonify(dict(row))


from reports import bp  # noqa: E402

app.register_blueprint(bp)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8080)
