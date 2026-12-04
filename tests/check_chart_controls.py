"""Browser regression check. Install Playwright and its Chromium browser, then run this file.

Pass --channel chrome to use an existing Chrome installation.
"""

import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def check(channel):
    article = Path(__file__).resolve().parents[1] / "docs" / "study" / "index.html"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=channel)
        page = browser.new_page(offline=True, viewport={"width": 1280, "height": 900})
        page.goto(article.as_uri() + "?sample=original#related-letters")
        chart = page.locator("#related-letters")
        expect(chart.locator("select")).to_have_value("original")
        assert abs(chart.bounding_box()["y"]) < 32
        cell = chart.locator('rect[data-row="20"][data-col="16"]')
        tooltip = page.locator("#chart-tooltip")
        for sample, line in (("original", "29 of 29 words containing Q (100.0%)"),
                             ("all", "28 of 28 puzzle days containing Q (100.0%)")):
            chart.locator("select").select_option(sample)
            expect(page.locator("#sample-vowel-counts")).to_have_value(sample)
            cell.hover()
            # Browsers can deliver scrolling after pointer movement when moving a chart into view.
            page.evaluate("window.dispatchEvent(new Event('scroll'))")
            expect(tooltip).to_be_visible()
            expect(tooltip.locator(".count")).to_have_text(line)
        cell.focus()
        cell.press("ArrowRight")
        expect(tooltip.locator("strong")).to_have_text("U alongside R")
        page.keyboard.press("Escape")
        expect(tooltip).to_be_hidden()
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel")
    check(parser.parse_args().channel)
