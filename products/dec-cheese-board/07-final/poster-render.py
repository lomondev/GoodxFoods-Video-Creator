import asyncio
from pathlib import Path
from playwright.async_api import async_playwright
V={"4x5":dict(w=1080,h=1350,t1="84px",t2="46px",gap1="26px",gap2="26px",ph="540px",steps="none"),
   "9x16":dict(w=1080,h=1920,t1="96px",t2="52px",gap1="56px",gap2="38px",ph="760px",steps="flex")}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for k,v in V.items():
            pg=await b.new_page(viewport={"width":v["w"],"height":v["h"]},device_scale_factor=1)
            await pg.goto(Path("poster.html").resolve().as_uri())
            css=":root{"+";".join(f"--{a}:{x}" for a,x in v.items() if a not in("w","h"))+f";--w:{v['w']}px;--h:{v['h']}px}}"
            await pg.add_style_tag(content=css)
            await pg.evaluate("document.fonts.ready")
            await pg.wait_for_timeout(400)
            await pg.screenshot(path=f"cheeseboard-poster-{k}.png")
        await b.close()
asyncio.run(main())
