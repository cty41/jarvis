"""Exercise the selected engine with synthetic text and no document input."""
import subprocess
import sys
from assets import valid
from render import locate, sync_playwright

if not valid():
    print("Run setup.ps1 -Group pdf to refresh browser assets", file=sys.stderr)
    raise SystemExit(20)
with sync_playwright() as pw:
    executable = locate(pw.chromium)
    try:
        browser = pw.chromium.launch(executable_path=executable)
    except Exception as error:
        # The bundled headless shell can launch even without a full browser.
        if executable or "Executable doesn't exist" not in str(error):
            raise
        if "--install-browser" not in sys.argv[1:]:
            print("Missing Chromium. Use -InstallBrowser after consent or set JARVIS_CHROMIUM.", file=sys.stderr)
            raise SystemExit(21)
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"],
                       stdout=sys.stderr, check=True)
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
