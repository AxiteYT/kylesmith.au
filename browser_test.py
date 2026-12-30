import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright


class Site(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] in ("/resume", "/projects", "/blog"):
            self.path = self.path.split("?")[0] + ".html"
        super().do_GET()


os.chdir("dist")
with ThreadingHTTPServer(("127.0.0.1", 0), Site) as server, sync_playwright() as p:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    b = p.chromium.launch(executable_path=os.getenv("CHROME_PATH"))
    q = b.new_page(reduced_motion="reduce")
    errors = []
    q.on("pageerror", lambda e: errors.append(str(e)))
    q.set_default_timeout(5000)
    for w in [320, 375, 768, 1280]:
        q.set_viewport_size({"width": w, "height": 800})
        q.goto(f"http://127.0.0.1:{server.server_port}/")
        assert q.locator("button").is_hidden()
        assert q.evaluate("Array.from(document.images).every(i=>i.naturalWidth>0)")
        for route in ("projects", "resume"):
            assert q.evaluate("document.documentElement.scrollWidth<=innerWidth")
            q.locator(f'a[href="/{route}"]').click()
            assert q.evaluate("document.documentElement.scrollWidth<=innerWidth")
            if route == "resume":
                for a in q.locator("footer a").all():
                    with q.expect_download() as ev:
                        a.click()
                    d = ev.value
                    assert (
                        d.path().read_bytes() == Path(d.suggested_filename).read_bytes()
                    )
            q.locator(".back").first.click()
        print(w, "passed")
    q.emulate_media(reduced_motion="no-preference")
    q.locator("button").click()
    assert "Play" in q.locator("button").inner_text()
    assert not errors, errors
    b.close()
    server.shutdown()
