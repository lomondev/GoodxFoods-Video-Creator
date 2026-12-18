#!/usr/bin/env python3
"""make_cover.py SPEC.json FONT_DIR OUT_BASENAME
Renders a 1080x1920 GoodsxFoods review cover (PNG + JPG) plus a 4:5 grid-crop preview.
All text in Phetsarath OT Regular (FONT_DIR/PhetsarathOT-Regular.ttf), no bold.
Spec keys: background, kicker, title, title_latin, hook, chips[<=3], trust, brand, ai_note."""
import base64, json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

spec_path, font_dir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
spec = json.loads(spec_path.read_text(encoding="utf-8"))
bg = (spec_path.parent / spec["background"]).resolve()
mime = "image/png" if bg.suffix.lower() == ".png" else "image/jpeg"
bg_uri = f"data:{mime};base64,{base64.b64encode(bg.read_bytes()).decode()}"

def face() -> str:
    ttf = (font_dir / "PhetsarathOT-Regular.ttf").resolve().as_uri()
    return f"@font-face{{font-family:PHET;font-weight:400;font-style:normal;src:url('{ttf}') format('truetype');}}"

chips = "".join(f'<span class="chip">{c}</span>' for c in spec.get("chips", [])[:3])
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{face()}
:root{{--green:#1f6b3d;--gold:#f4c430;--cream:#fff8e7;--ink:#121212}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#000;font-family:PHET;font-synthesis:none}}
.bg{{position:absolute;inset:0;background:url('{bg_uri}') center/cover no-repeat;filter:saturate(1.08) contrast(1.04)}}
.shade{{position:absolute;inset:0;background:
  linear-gradient(180deg,rgba(0,0,0,.78) 0%,rgba(0,0,0,.55) 26%,rgba(0,0,0,0) 46%,rgba(0,0,0,0) 62%,rgba(0,0,0,.72) 84%,rgba(0,0,0,.9) 100%)}}
.top{{position:absolute;left:72px;right:72px;top:300px}}
.kicker{{display:inline-block;background:var(--green);color:#fff;font-weight:400;font-size:38px;padding:10px 26px;border-radius:999px;letter-spacing:.5px}}
.title{{margin-top:26px;color:#fff;font-weight:400;font-size:118px;line-height:1.12;text-shadow:0 6px 24px rgba(0,0,0,.55)}}
.latin{{display:block;color:var(--gold);font-size:104px;font-weight:400;letter-spacing:1px}}
.hook{{display:inline-block;margin-top:18px;background:var(--gold);color:var(--ink);font-weight:400;font-size:84px;padding:6px 34px 14px;border-radius:22px;transform:rotate(-2deg);box-shadow:0 10px 30px rgba(0,0,0,.35)}}
.chips{{position:absolute;left:72px;right:72px;bottom:500px;display:flex;flex-direction:column;gap:18px;align-items:flex-start}}
.chip{{background:rgba(255,248,231,.94);color:var(--ink);font-weight:400;font-size:46px;padding:12px 30px;border-radius:18px;border-left:12px solid var(--green);box-shadow:0 8px 24px rgba(0,0,0,.3)}}
.trust{{position:absolute;left:72px;right:72px;bottom:400px;color:#fff;font-weight:400;font-size:32px;display:flex;align-items:center;gap:14px}}
.trust .tick{{width:44px;height:44px;border-radius:50%;background:var(--green);display:flex;align-items:center;justify-content:center;flex:0 0 44px}}
.trust .tick svg{{width:26px;height:26px}}
.brand{{position:absolute;left:72px;bottom:330px;color:var(--gold);font-weight:400;font-size:44px;letter-spacing:.5px}}
.ai{{position:absolute;right:40px;top:40px;color:rgba(255,255,255,.75);font-size:24px;font-weight:400}}
</style></head><body>
<div class="bg"></div><div class="shade"></div>
<div class="ai">{spec.get('ai_note','')}</div>
<div class="top"><span class="kicker">{spec['kicker']}</span>
<div class="title">{spec['title']}<span class="latin">{spec.get('title_latin','')}</span></div>
<span class="hook">{spec['hook']}</span></div>
<div class="chips">{chips}</div>
<div class="trust"><span class="tick"><svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></span>{spec['trust']}</div>
<div class="brand">{spec['brand']}</div>
</body></html>"""
(out.parent).mkdir(parents=True, exist_ok=True)
html_path = out.with_suffix(".html"); html_path.write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(html_path.resolve().as_uri()); pg.wait_for_timeout(600)
    pg.evaluate("document.fonts.ready")
    png = out.with_suffix(".png"); pg.screenshot(path=str(png)); b.close()
from PIL import Image
im = Image.open(png).convert("RGB")
im.save(out.with_suffix(".jpg"), quality=92)
im.crop((0, 285, 1080, 1635)).save(out.parent / (out.stem + "-grid4x5.jpg"), quality=88)
print("wrote", png, out.with_suffix(".jpg"))
