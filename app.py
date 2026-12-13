"""Local prompt library. Run with python app.py."""
import json
import sys
import webbrowser
from contextlib import closing
import sqlite3
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = Path(__file__).resolve().parent
DB = (Path(sys.executable).parent if getattr(sys,"frozen",False) else ROOT) / "library.sqlite3"
SEEDS = [
    ("拆解算法思路", "算法", "请用 {{语言}} 帮我理解 {{算法}}。先给一个最小例子，逐步列出变量变化，再解释时间和空间复杂度。最后给一道变式题，等我作答。"),
    ("定位报错原因", "开发", "我正在使用 {{语言}}。请根据以下报错指出最可能的原因，并给出验证步骤。缺少信息时请先提问。\n{{报错}}"),
    ("模拟技术面试", "求职", "你是 {{岗位}} 面试官。围绕 {{项目}} 每次问一个问题，等我回答后再追问。"),
    ("整理课堂笔记", "学习", "请提取下列笔记的核心概念，标出不确定之处，并设计三道自测题。\n{{笔记}}"),
]


def initialize():
    with closing(sqlite3.connect(DB)) as db, db:
        if not db.execute("PRAGMA user_version").fetchone()[0]:
            db.execute("CREATE TABLE prompts(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, category TEXT, body TEXT)")
            db.executemany("INSERT INTO prompts(title,category,body) VALUES(?,?,?)", SEEDS)
            db.execute("PRAGMA user_version=1")


class Handler(BaseHTTPRequestHandler):
    def reply(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode())

    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write((ROOT / "index.html").read_bytes())
        elif self.path == "/api/prompts":
            with closing(sqlite3.connect(DB)) as db, db:
                db.row_factory = sqlite3.Row
                self.reply([dict(row) for row in db.execute("SELECT * FROM prompts ORDER BY id")])
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/api/prompts" or self.headers.get_content_type() != "application/json":
            return self.reply("请求格式错误", 400)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 500000:
                raise ValueError
            item = json.loads(self.rfile.read(size))
            key = item.get("id")
            if key is not None and (type(key) is not int or not 0 < key < 2**63):
                raise ValueError
            with closing(sqlite3.connect(DB)) as db, db:
                if item.get("delete") is True:
                    cursor = db.execute("DELETE FROM prompts WHERE id=?", (key,))
                else:
                    values = [item[k].strip() for k in ("title", "category", "body")]
                    if not all(values):
                        raise ValueError
                    if key is None:
                        cursor = db.execute("INSERT INTO prompts(title,category,body) VALUES(?,?,?)", values)
                        key = cursor.lastrowid
                    else:
                        cursor = db.execute("UPDATE prompts SET title=?,category=?,body=? WHERE id=?", values + [key])
                if not cursor.rowcount:
                    return self.reply("记录不存在，请刷新", 404)
            self.reply(key)
        except (ValueError, AttributeError, KeyError, TypeError):
            self.reply("请检查字段是否为空或内容过长", 400)


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            DB = Path(folder)/"test.db"
            initialize()
            assert (ROOT/"index.html").exists()
        sys.exit(0)
    initialize()
    print("打开 http://127.0.0.1:8765")
    server = HTTPServer(("127.0.0.1", 8765), Handler)
    if getattr(sys,"frozen",False):
        webbrowser.open("http://127.0.0.1:8765")
    server.serve_forever()

