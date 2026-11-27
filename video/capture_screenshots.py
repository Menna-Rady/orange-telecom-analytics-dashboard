"""Capture every real dashboard tab and a few real interactions.

Run with the Dash server already listening on http://127.0.0.1:8050:
    python video/capture_screenshots.py
Screenshots are saved at 2x device scale into docs/screenshots/.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
URL = "http://127.0.0.1:8050"

TABS = [
    ("tab-1", "executive-overview"),
    ("tab-2", "customer-churn"),
    ("tab-3", "telecom-usage"),
    ("tab-4", "smartphones"),
    ("tab-5", "statistics"),
    ("tab-6", "calculations"),
    ("tab-7", "predictive-model"),
    ("tab-8", "eda"),
    ("tab-9", "insights"),
    ("tab-10", "recommendations"),
    ("tab-11", "defense"),
]


def settle(page):
    page.wait_for_selector("#page-content", timeout=60000)
    page.wait_for_function(
        "() => document.querySelectorAll('#page-content *').length > 20", timeout=60000
    )
    page.wait_for_timeout(2200)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080}, device_scale_factor=2
        )
        page = context.new_page()
        page.goto(URL, wait_until="networkidle", timeout=90000)
        settle(page)

        for number, (tab_id, slug) in enumerate(TABS, start=1):
            page.locator("#page-tabs .tab").nth(number - 1).click()
            settle(page)
            path = OUT / f"page{number:02d}_{slug}.png"
            page.screenshot(path=str(path), full_page=False)
            print(f"saved {path.name}")

        # Real interaction evidence used in the walkthrough and README.
        page.locator("#page-tabs .tab").first.click()
        settle(page)
        page.locator("#contract-filter input").first.uncheck()
        page.wait_for_timeout(1800)
        page.screenshot(path=str(OUT / "interaction-contract-filter.png"))
        print("saved interaction-contract-filter.png")

        page.locator("#contract-filter input").first.check()
        page.wait_for_timeout(1200)
        try:
            page.locator("#donut-chart .svg-container").click(
                position={"x": 315, "y": 60}, force=True, timeout=5000
            )
            page.wait_for_timeout(1500)
            page.screenshot(path=str(OUT / "interaction-donut-crossfilter.png"))
            print("saved interaction-donut-crossfilter.png")
        except Exception as exc:
            print(f"donut cross-filter capture skipped: {exc}")

        page.locator("#page-tabs .tab").nth(2).click()
        settle(page)
        try:
            page.locator("#telecom-segment-filter .Select-control").click(timeout=5000)
            combo = page.locator('#telecom-segment-filter input[role="combobox"]')
            combo.fill("High Value")
            page.keyboard.press("Enter")
            page.wait_for_timeout(1800)
            page.screenshot(path=str(OUT / "interaction-segment-filter.png"))
            print("saved interaction-segment-filter.png")
        except Exception as exc:
            print(f"segment filter capture skipped: {exc}")

        browser.close()


if __name__ == "__main__":
    main()
