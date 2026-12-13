import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 794, "height": 1123}, device_scale_factor=3)
        await pg.goto((Path(__file__).resolve().parent / "cover-global.html").as_uri())
        await pg.evaluate("document.fonts.ready")
        await pg.wait_for_timeout(300)
        await pg.screenshot(path=str(Path(__file__).resolve().parent / "CanNet-Handbook-Global-Cover.png"), full_page=False)
        await pg.pdf(path=str(Path(__file__).resolve().parent / "CanNet-Handbook-Global-Cover.pdf"), width="210mm", height="297mm", print_background=True, margin={"top":"0","right":"0","bottom":"0","left":"0"})
        await b.close()
asyncio.run(main())
