import asyncio, pathlib
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).parent
SRC = (ROOT / "laporan_fmcg.html").as_uri()
OUT = ROOT / "Laporan_FMCG_2023-2025.pdf"


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1280, "height": 720})
        await pg.goto(SRC)
        await pg.wait_for_timeout(300)
        await pg.pdf(path=str(OUT), width="1280px", height="720px", print_background=True,
                     margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
        n = await pg.evaluate("document.querySelectorAll('.page').length")
        await b.close()
    print(f"{OUT.name}: {n} halaman")


asyncio.run(main())
