import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel='chrome'); pg=await b.new_page()
        await pg.goto(sys.argv[1],wait_until='networkidle')
        await pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')")
        await pg.wait_for_timeout(2500)
        await pg.emulate_media(media='print')
        await pg.pdf(path=sys.argv[2],format='A4',print_background=True,margin=dict(top='18mm',bottom='18mm',left='16mm',right='16mm'))
        await b.close()
asyncio.run(main())
