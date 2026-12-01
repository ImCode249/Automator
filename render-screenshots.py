"""Render the README screenshots from the Phase 2 design prototype.

Run on your own machine (needs Python Playwright and Brave or Chrome installed):

    python3 GitHub/render-screenshots.py

Writes images/{home,editor,spotify}-{light,dark}.png next to this script.
Do NOT copy this script to the GitHub repo; only README.md and images/ go there.
Swap any PNG for a real phone screenshot (same file name) and the README keeps working.
"""
import asyncio
from pathlib import Path

from playwright.async_api import async_playwright

HERE = Path(__file__).resolve().parent
PROTO = (HERE.parent / "Design" / "Phase2" / "261007-Prototype.html").as_uri()
OUT = HERE / "images"
BROWSER = "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser"  # or Chrome's path

# Shizuku ready, so the screenshots show no red banner or error row.
PREP = """
S.shizuku = 'ready';
S.autos.find(a => a.id === 2).last = { ago: 25, at: '07:45 today' };
"""
SHOTS = {
    "home": "",
    "editor": "ACT.open('1');",
    "spotify": "ACT.open('3'); S.add = { open: 'media', edit: 0,"
               " cfg: { ...defaultCfg('media'), ...S.sheet.actions[0] } };",
}


async def main():
    OUT.mkdir(exist_ok=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=BROWSER, headless=True)
        page = await browser.new_page(viewport={"width": 1200, "height": 1100}, device_scale_factor=2)
        await page.goto(PROTO, wait_until="networkidle")
        await page.wait_for_timeout(1000)  # web font
        for name, js in SHOTS.items():
            await page.evaluate("() => { S = seed(); }")
            await page.evaluate("() => {" + PREP + js + " S.enter = null; render(); }")
            await page.wait_for_timeout(500)
            for theme in ("light", "dark"):
                await page.locator(f".ph.{theme}").screenshot(
                    path=str(OUT / f"{name}-{theme}.png"), animations="disabled")
                print("wrote", OUT / f"{name}-{theme}.png")
        await browser.close()


asyncio.run(main())
