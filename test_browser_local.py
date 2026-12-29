"""Optional developer browser smoke test (not part of stdlib test discovery)."""
from pathlib import Path
from http.server import ThreadingHTTPServer
from threading import Thread
from web import Handler
import json

def main():
    import argparse,os,tempfile
    from playwright.sync_api import sync_playwright
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chrome",default=os.environ.get("CHROME_TEST_BINARY"),help="path to installed Chrome for Testing")
    parser.add_argument("--out",help="optional directory for fresh screenshots")
    args=parser.parse_args()
    if not args.chrome:parser.error("provide --chrome or CHROME_TEST_BINARY; this developer check needs Playwright + Chrome")
    screenshot_tmp=tempfile.TemporaryDirectory()
    sv=ThreadingHTTPServer(("127.0.0.1",0),Handler);Thread(target=sv.serve_forever,daemon=True).start()
    url=f"http://127.0.0.1:{sv.server_port}"
    chrome=args.chrome
    p=Path(args.out) if args.out else Path(screenshot_tmp.name);p.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
     br=pw.chromium.launch(executable_path=chrome,headless=True,chromium_sandbox=True)
     errors=[];pg=br.new_page(viewport={"width":1120,"height":1080});pg.on("pageerror",lambda e:errors.append(str(e)));pg.goto(url)
     for scene,answer,phrase in [("boundary","HOLD","x = 3"),("rewrite","CLEAR","All answers agree"),("domain","HOLD","x = 7"),("prose","HOLD","a human must read"),("missing","HOLD","question missing"),("irrational","HOLD","unique root of"),("realrewrite","CLEAR","every exact sign cell and root")]:
      pg.locator(f"button[data-key={scene}]").click();assert answer in pg.locator(".stamp").inner_text();assert phrase in pg.locator(".why").inner_text(),scene
      if scene=="irrational":
       pg.locator("summary").click();assert "isolated interior roots" in pg.locator("details").inner_text();pg.screenshot(path=str(p/"chrome-real-desktop.png"),full_page=True)
     pg.set_viewport_size({"width":393,"height":852});pg.goto(Path("demo/preview.html").resolve().as_uri());pg.locator('button[data-key="irrational"]').click();assert "unique root" in pg.locator(".why").inner_text()
     assert pg.evaluate("document.documentElement.scrollWidth <= window.innerWidth");pg.locator(".folder").screenshot(path=str(p/"chrome-real-mobile.png"));assert not errors,errors;br.close()
    sv.shutdown();sv.server_close();screenshot_tmp.cleanup();print("PASS: true Chrome 7 scenes, real certificate details and mobile no-overflow; no JS errors.")

if __name__=="__main__":
    main()
