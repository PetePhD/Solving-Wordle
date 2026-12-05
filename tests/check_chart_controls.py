"""Browser regression check. Install Playwright and its Chromium browser, then run this file.

Pass --channel chrome to use an existing Chrome installation.
"""

import argparse
import re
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
        # Follow a board from the exploration into the optimal policy.
        page.locator("#tree-pool").select_option("original")
        page.locator("#apply-feedback").click()
        expect(page.locator("#turn-title")).to_have_text("Turn 2 · Play SLIMY")
        expect(page.locator("#turn-bounds")).to_contain_text("195 answers")
        page.locator("#undo-turn").click()
        for _ in range(5):
            page.locator("#hardest-reply").click()
        expect(page.locator("#turn-title")).to_contain_text("solved on turn 5")

        # The distribution bars replay the same games they count.
        page.locator("#benchmark-pool").select_option("expanded")
        page.get_by_role("button", name=re.compile(r"^Fixed opening · Turn 6")).click()
        expect(page.locator("#tree-strategy")).to_have_value("fixed")
        expect(page.locator("#turn-title")).to_contain_text("solved on turn 6")

        page.set_viewport_size({"width": 390, "height": 844})
        page.locator("#proof-first").fill("CRANE")
        page.locator("#proof-second").fill("STINT")
        page.locator("#proof-third").fill("FUZZY")
        page.locator("#proof-form button").click()
        expect(page.locator("#proof-result .history-row")).to_have_count(3)
        expect(page.locator("#proof-result strong")).to_contain_text(" or ")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel")
    check(parser.parse_args().channel)
