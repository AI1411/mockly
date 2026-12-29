import os
import subprocess as sp
import tempfile
from pathlib import Path

exe = Path(__file__).resolve().with_name("mockly")


def run(*args, code=0, **opts):
    p = sp.run([exe, *args], capture_output=True, text=True, timeout=10, **opts)
    assert p.returncode == code, (p.returncode, p.stdout, p.stderr)
    return p.stdout + p.stderr


with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    import http.client
    import json
    import runpy
    import threading

    server = runpy.run_path(str(exe))["server"]
    f = Path("users.json")
    f.write_text('[{"id":1},{"id":1}]')
    run("users.json", code=2)
    f.write_text('[{"id":1}]')
    run("users.json", "--error-rate", "1.5", code=2)
    wait = []

    def req(method, path="", body="{}", code=200):
        c = http.client.HTTPConnection(*srv.server_address, timeout=3)
        c.request(method, "/users" + path, body)
        r = c.getresponse()
        assert r.status == code, r.status
        return json.loads(r.read() or b"null")

    with server(f, 0.5, 0, 0, wait.append) as srv:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        assert req("POST", code=201)["id"] == 2
        req("PUT", "/2", '{"name":"A"}')
        assert req("GET", "/2")["name"] == "A"
        req("DELETE", "/2", code=204)
        req("GET", "/2", code=404)
        req("GET", "/x", code=400)
        assert req("GET") == [{"id": 1}] and set(wait) == {0.5}
        srv.shutdown()
    assert f.read_text() == '[{"id":1}]'
    from concurrent.futures import ThreadPoolExecutor

    with server(f, 0, 0, 0) as srv:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        with ThreadPoolExecutor(4) as pool:
            ids = list(pool.map(lambda _: req("POST", code=201)["id"], range(12)))
        assert len(set(ids)) == 12
        req("PUT", "/999", code=404)
        req("POST", body="[]", code=400)
        srv.shutdown()
    with server(f, 0, 1, 0) as srv:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        req("DELETE", "/1", code=503)
        srv.shutdown()
    import contextlib
    import io

    spec = Path("api.yaml")
    spec.write_text("""openapi: 3.0.0
paths:
  /users:
    get:
      responses:
        '200':
          content:
            application/json:
              example: [1, 2]
  /users/more:
    get:
      responses:
        200:
          content:
            application/json:
              example: {id: 7}
""")
    with contextlib.redirect_stderr(io.StringIO()) as log, server(spec, 0, 0, 0) as srv:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        assert req("GET", "?secret=hidden") == [1, 2]
        assert req("GET", "/more") == {"id": 7}
        req("GET", "/hidden", code=404)
        srv.shutdown()
    assert "hidden" not in log.getvalue() and "404" in log.getvalue()
    spec.write_text(
        "openapi: 3.0.0\npaths: { /users: { $ref: https://example.invalid } }"
    )
    run("api.yaml", code=2)
print("CLI checks passed")

with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    Path("users.json").write_text('[{"id":1}]')
    assert "GET /users" in run("users.json", "--check", "--port", "0")
    s = run("users.json", "--delay", "500", "--error-rate", "2", code=2)
    assert "500ms" in s and "0.1" in s
    Path("users.json").write_text('[{"id":1},{"id":1}]')
    assert "item 2" in run("users.json", "--check", code=2)
    f = Path("users.json")
    f.write_text("[]")
    with (
        contextlib.redirect_stderr(io.StringIO()) as log,
        server(f, 0, 0, 0, log="errors") as srv,
    ):
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        req("GET")
        req("GET", "/1", code=404)
        srv.shutdown()
    assert "404" in log.getvalue() and "200" not in log.getvalue()
