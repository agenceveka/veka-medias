"""VEKA « Information importante » poster template (feed 4:5 + story 9:16).
usage: python3 info_template.py config.json OUTDIR
config keys: slug, label, airline_logo (path or null), source, title, date_label, date_value,
             points [list of str], alert_title, alert_text, footer_note
"""
import asyncio, json, shutil, sys
from pathlib import Path
from playwright.async_api import async_playwright

NAVY, BLUE, YELLOW, RED = "#0A2A66", "#1A4FB5", "#FFC72C", "#C8102E"
cfg = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
if cfg.get("background"):
    shutil.copy(cfg["background"], out / "background.png")
if cfg.get("airline_logo"):
    shutil.copy(cfg["airline_logo"], out / "airline_logo.png")

LABEL_ICONS = {
    "warning": f'<svg width="30" height="30" viewBox="0 0 24 24"><path fill="{NAVY}" d="M12 2 1 21h22L12 2zm1 15h-2v-2h2v2zm0-4h-2V9h2v4z"/></svg>',
    "plane": f'<svg width="30" height="30" viewBox="0 0 24 24"><path fill="{NAVY}" d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z"/></svg>',
}
DATE_ICONS = {
    "calendar": f'<svg width="58" height="58" viewBox="0 0 24 24" style="flex:none"><rect x="3" y="5" width="18" height="16" rx="2" fill="none" stroke="{BLUE}" stroke-width="2"/><path d="M3 10h18M8 3v4M16 3v4" stroke="{BLUE}" stroke-width="2"/></svg>',
    "ticket": f'<svg width="58" height="58" viewBox="0 0 24 24" style="flex:none"><path d="M3 7h18v3a2 2 0 0 0 0 4v3H3v-3a2 2 0 0 0 0-4z" fill="none" stroke="{BLUE}" stroke-width="2" stroke-linejoin="round"/><path d="M14 7v10" stroke="{BLUE}" stroke-width="2" stroke-dasharray="2 2"/></svg>',
}

def html(w, h, story):
    pad = 70
    band = (880 if story else 580) if cfg.get("background") else (760 if story else 430)
    bandbg = (f"linear-gradient(90deg,rgba(10,42,102,.85) 0%,rgba(10,42,102,.35) 60%,rgba(10,42,102,.1) 100%),url('background.png') center {cfg.get('bg_pos_story' if story else 'bg_pos','65%')}/cover"
              if cfg.get("background") else f"linear-gradient(160deg,{BLUE} 0%,{NAVY} 100%)")
    top = 230 if story else 70
    logo = f'<img src="airline_logo.png" style="max-height:{70 if story else 58}px;max-width:520px;display:block">' if cfg.get("airline_logo") else ""
    pts = "".join(f'<div style="display:flex;gap:18px;margin-top:18px"><div style="flex:none;width:16px;height:16px;border-radius:50%;background:{YELLOW};margin-top:14px"></div><div>{p}</div></div>' for p in cfg.get("points", []))
    return f"""<html><head><meta charset='utf-8'><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{w}px;height:{h}px;overflow:hidden;font-family:'Poppins',sans-serif;color:{NAVY};background:#F4F7FD}}
.logo{{display:inline-flex;font-weight:800;line-height:1}} .logo .v{{background:{BLUE};color:#fff;padding:0 .12em}} .logo .e{{padding-left:.06em}}
.logo.w .v{{background:#fff;color:{BLUE}}} .logo.w .e{{color:#fff}}
</style></head><body>
<div style="position:absolute;left:0;right:0;top:0;height:{band}px;background:{bandbg}"></div>
<div style="position:absolute;left:{pad}px;right:{pad}px;top:{top}px;color:#fff">
  <div style="display:flex;justify-content:space-between;align-items:center">
    <div class="logo w" style="font-size:{86 if story else 74}px"><span class="v">V</span><span class="e">EKA</span></div>
    <div style="display:flex;align-items:center;gap:12px;background:{YELLOW};color:{NAVY};border-radius:999px;padding:10px 26px;font-weight:800;font-size:26px;letter-spacing:.08em">
      {LABEL_ICONS[cfg.get('label_icon','warning')]}{cfg['label']}</div>
  </div>
  <div style="font-size:{70 if story else 52}px;font-weight:800;line-height:1.08;margin-top:{60 if story else 34}px;max-width:{'100%' if not cfg.get('background') else cfg.get('title_max_story' if story else 'title_max', '640px' if story else '560px')};text-shadow:0 2px 18px rgba(0,0,0,.35)">{cfg['title']}</div>
</div>
<div style="position:absolute;left:{pad - 20}px;right:{pad - 20}px;top:{band - (150 if cfg.get("background") else 70)}px;background:#fff;border-radius:34px;box-shadow:0 24px 60px rgba(10,42,102,.18);padding:44px 50px 46px">
  <div style="display:flex;justify-content:space-between;align-items:center;gap:30px">
    {logo}
    <div style="font-size:22px;color:#5b6b8c;text-align:right">Source :<br><b style="color:{NAVY}">{cfg['source']}</b></div>
  </div>
  <div style="margin-top:34px;display:flex;align-items:center;gap:22px;background:#EEF3FC;border-radius:22px;padding:22px 28px">
    {DATE_ICONS[cfg.get('date_icon','calendar')]}
    <div><div style="font-size:22px;font-weight:700;letter-spacing:.12em;color:{BLUE}">{cfg['date_label'].upper()}</div>
    <div style="font-size:{46 if story else 40}px;font-weight:800;line-height:1.15">{cfg['date_value']}</div></div>
  </div>
  <div style="font-size:{36 if story else 30}px;line-height:1.4;margin-top:16px">{pts}</div>
  <div style="margin-top:32px;border-left:10px solid {cfg.get('alert_color',RED)};background:{cfg.get('alert_bg','#FDF0F2')};border-radius:18px;padding:24px 30px">
    <div style="font-size:24px;font-weight:800;letter-spacing:.1em;color:{cfg.get('alert_color',RED)}">{cfg['alert_title'].upper()}</div>
    <div style="font-size:{35 if story else 29}px;font-weight:600;line-height:1.38;margin-top:8px">{cfg['alert_text']}</div>
  </div>
</div>
<div style="position:absolute;left:0;right:0;bottom:{(170 if story else 0)}px;padding:0 {pad}px">
  <div style="display:flex;align-items:center;gap:20px;background:{NAVY};color:#fff;border-radius:{(28 if story else 0)}px;padding:26px 34px;{'' if story else 'margin:0 -70px;padding:30px 70px;'}">
    <svg width="54" height="54" viewBox="0 0 24 24" style="flex:none"><rect x="6" y="2" width="12" height="20" rx="3" fill="none" stroke="{YELLOW}" stroke-width="2"/><circle cx="12" cy="18" r="1.2" fill="{YELLOW}"/></svg>
    <div style="flex:1"><div style="font-size:26px;font-weight:700;line-height:1.3">{cfg['footer_note']}</div>
    <div style="font-size:22px;opacity:.85;margin-top:4px">Infos et réservations : 05 353 6508 · 06 406 8191</div></div>
  </div>
</div>
</body></html>"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        for w, h, story, name in ((1080, 1350, False, "feed"), (1080, 1920, True, "story")):
            f = out / f"{name}.html"; f.write_text(html(w, h, story))
            pg = await b.new_page(viewport={"width": w, "height": h})
            await pg.goto(f.resolve().as_uri()); await pg.wait_for_timeout(400)
            await pg.screenshot(path=str(out / f"{cfg['slug']}_{name}.png")); await pg.close()
        await b.close()
asyncio.run(main())
