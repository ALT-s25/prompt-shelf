import json
import tempfile
import threading
import unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError
import app


class LibraryTest(unittest.TestCase):
    def test_lifecycle(self):
        with tempfile.TemporaryDirectory() as folder:
            original = app.DB
            self.addCleanup(setattr, app, "DB", original)
            app.DB = app.Path(folder) / "test.sqlite3"
            app.initialize()
            with app.HTTPServer(("127.0.0.1", 0), app.Handler) as server:
                threading.Thread(target=server.serve_forever, daemon=True).start()
                url = f"http://127.0.0.1:{server.server_port}/api/prompts"

                def api(data=None):
                    payload = json.dumps(data).encode() if data else None
                    req = Request(url, payload, {"Content-Type": "application/json"})
                    with urlopen(req, timeout=3) as res:
                        return json.load(res)

                try:
                    initial = api()
                    item = dict(title="O'Brien", category="测试", body="{{变量}}")
                    item["id"] = api(item)
                    self.assertEqual(api()[-1], item)
                    item["body"] = "修改"
                    api(item)
                    self.assertEqual(api()[-1], item)
                    with self.assertRaises(HTTPError) as err:
                        api(dict(item, body=" "))
                    err.exception.close()
                    self.assertEqual(err.exception.code, 400)
                    api(dict(id=item["id"], delete=True))
                    app.initialize()
                    self.assertEqual(api(), initial)
                finally:
                    server.shutdown()

