import os
from pathlib import Path
from playwright.sync_api import sync_playwright

def main():
    output=Path("screenshots")
    output.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={"width":1440,"height":1000},device_scale_factor=1)
        page.goto("http://127.0.0.1:8501",wait_until="domcontentloaded")
        button=page.get_by_role("button",name=os.environ["DEMO_ACTION"],exact=True)
        button.wait_for(timeout=90000)
        page.screenshot(path=str(output/"desktop-start.png"))
        button.click()
        page.get_by_role("button",name=os.environ["DEMO_EXPORT"],exact=True).wait_for(timeout=120000)
        results=page.get_by_role("heading",name="Results",exact=True)
        results.scroll_into_view_if_needed()
        assert page.locator('[data-testid="stException"]').count()==0
        page.screenshot(path=str(output/"desktop-results.png"))
        page.set_viewport_size({"width":390,"height":844})
        results.scroll_into_view_if_needed()
        page.screenshot(path=str(output/"mobile-results.png"))
        assert page.locator('[data-testid="stException"]').count()==0
        browser.close()

if __name__=="__main__":
    main()
