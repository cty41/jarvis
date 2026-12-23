"""Exercise the selected engine with synthetic text and no document input."""
from assets import valid
from render import locate, sync_playwright

if not valid():
    raise SystemExit("Run setup.ps1 -Group pdf to refresh browser assets")
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=locate(pw.chromium))
    try:
        page = browser.new_page(offline=True)
        page.set_content("<span>中文</span>")
        session = page.context.new_cdp_session(page)
        session.send("DOM.enable")
        session.send("CSS.enable")
        root = session.send("DOM.getDocument")["root"]["nodeId"]
        node = session.send("DOM.querySelector", {"nodeId": root, "selector": "span"})
        fonts = session.send("CSS.getPlatformFontsForNode", node)["fonts"]
        if not any(f["glyphCount"] and "lastresort" not in f["familyName"].lower() for f in fonts):
            raise SystemExit("Check CJK fonts")
    finally:
        browser.close()
