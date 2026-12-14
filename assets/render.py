"""Render assets/social-preview.html to assets/social-preview.png (1280x640).

  /path/to/python-with-playwright assets/render.py
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 640}, device_scale_factor=1)
    page.goto((HERE / "social-preview.html").as_uri())
    page.wait_for_selector("body[data-ready='1']", timeout=20000)
    page.screenshot(path=str(HERE / "social-preview.png"))
    browser.close()
print("wrote", HERE / "social-preview.png")
