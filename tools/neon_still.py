"""Capture the neon live HTML as a square still (exports/_neon_frame.png) for the neon icons.
Usage (repo root): python3 tools/neon_still.py && python3 tools/exports.py     — needs playwright + chromium."""
import pathlib
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1024, 'height': 1024})
    pg.goto('file://' + str(pathlib.Path('neon/ae-logo-neon-live.html').resolve()))
    pg.wait_for_timeout(6200)            # past ignition (2.5 s), mid breathing loop
    pg.screenshot(path='exports/_neon_frame.png'); b.close()
