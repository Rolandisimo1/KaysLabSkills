"""Render skills-map.html to docs/images/kays-lab-skills-map.png.

Usage, from the repo root:  python docs/images/src/render.py
Needs: pip install playwright && playwright install chromium
"""
import pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "kays-lab-skills-map.png"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1920, "height": 1000}, device_scale_factor=1)
    page.goto((HERE / "skills-map.html").as_uri())
    page.evaluate("document.fonts.ready")
    page.screenshot(path=str(OUT), full_page=True)
    browser.close()
print("wrote", OUT)
