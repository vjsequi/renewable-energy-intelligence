"""Optional offline C19-C22 keyboard smoke test with Playwright and local Chromium."""

from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright


def exercise(page):
    errors = []
    page.set_default_timeout(5000)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda _: errors.append("unexpected request"))
    page.on("console", lambda m: errors.append(m.text[:100]) if m.type == "error" else None)

    def load(name):
        page.set_content(Path(f"examples/portfolio-{name}.html").read_text())
        assert page.evaluate("document.body.scrollWidth <= innerWidth")

    load("outlook")
    chart = page.locator("#chart button")
    chart.first.focus()
    page.keyboard.press("ArrowRight")
    assert chart.nth(1).evaluate("el=>el===document.activeElement && el.tabIndex===0")
    assert chart.nth(1).get_attribute("aria-current") == "true"
    reading = page.locator('#reading[aria-live="polite"]').inner_text()
    assert "01:00" in reading and "MW" in reading
    assert all(button.get_attribute("aria-label") for button in chart.all())
    totals = page.locator('#totals[aria-live="polite"]')
    initial = totals.inner_text()
    page.locator("#latest").focus()
    page.keyboard.press("Space")
    assert totals.inner_text() != initial and "MWh" in totals.inner_text()
    page.goto("about:blank")
    load("replay")
    marker = page.locator('.marker[href="#site-W02"]')
    tip = page.locator("#site-tip[role=tooltip]")
    assert not tip.is_visible()
    marker.focus()
    assert "La Muela" in tip.inner_text() and tip.is_visible()
    page.keyboard.press("Escape")
    assert not tip.is_visible() and marker.evaluate("el=>el===document.activeElement")
    page.keyboard.press("Enter")
    page.locator("#site-W02[open]").wait_for()
    assert page.locator("#message[role=status]").inner_text().strip()
    assert not errors, errors


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=which("chromium"),
            headless=True,
            args=["--disable-background-networking", "--disable-sync", "--disable-default-apps"],
        )
        for width, colors in [(1280, "none"), (390, "active")]:
            page = browser.new_page(
                viewport={"width": width, "height": 920}, offline=True, forced_colors=colors
            )
            exercise(page)
            print("Passed", browser.version, width, colors)
            page.close()
        browser.close()
