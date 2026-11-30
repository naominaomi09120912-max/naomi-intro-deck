"""Build index.html (stage-ready web deck) from src/.

Usage:  python3 build.py
"""
from pathlib import Path
import html

ROOT = Path(__file__).parent
SRC = ROOT / "src"

# claude.ai asset ids -> local files in assets/
ASSETS = {
    "/_blob/884bc3bbc23f650dd455d295c290de4b": "assets/work.jpg",
}
ALTS = {
    'alt="女裝作品集3.jpg"': 'alt="禮服作品集：六套晚禮服與婚紗造型"',
}

VIEWER_CSS = """
/* ---- stage viewer ---- */
x-shape { display: block; box-sizing: border-box; }
x-shape[kind="ellipse"] { border-radius: 50%; }
html, body { margin: 0; height: 100%; background: #0F2A23; overflow: hidden; }
#stage { position: absolute; left: 50%; top: 50%; width: 1920px; height: 1080px; transform-origin: center center; }
#stage > section { position: absolute; inset: 0; width: 1920px; height: 1080px; display: none; overflow: hidden; }
#stage > section.active { display: flex; }
#stage > section { z-index: 0; }
#stage .bg, #stage .bc-grid { z-index: -1; }
#stage .bc { isolation: isolate; }
section aside { display: none; }
section p.pill { display: inline-block; }
body.idle { cursor: none; }
#progress { position: fixed; left: 0; bottom: 0; height: 5px; background: #2E4FD1; transition: width .3s ease; z-index: 5; }
#hud { position: fixed; right: 16px; bottom: 14px; font: 14px/1 system-ui, sans-serif; color: #B9D8C6; z-index: 6; display: flex; gap: 6px; align-items: center; transition: opacity .3s; }
body.idle #hud { opacity: 0; }
#hud button { background: rgba(15,42,35,.6); border: 1px solid #B9D8C6; color: inherit; border-radius: 6px; padding: 5px 10px; cursor: pointer; font: inherit; }
#blackout { position: fixed; inset: 0; background: #000; display: none; z-index: 9; }
body.black #blackout { display: block; }
#notes { position: fixed; left: 0; right: 0; bottom: 0; max-height: 38vh; overflow: auto; background: rgba(15,42,35,.95); color: #F3F4EF; font: 20px/1.6 "Noto Sans TC", system-ui, sans-serif; padding: 18px 28px 28px; display: none; z-index: 7; box-sizing: border-box; }
body.show-notes #notes { display: block; }
#notes .meta { font-size: 14px; color: #B9D8C6; letter-spacing: 2px; margin-bottom: 8px; display: flex; gap: 24px; }
#help { position: fixed; inset: 0; display: none; align-items: center; justify-content: center; background: rgba(15,42,35,.85); z-index: 8; }
body.show-help #help { display: flex; }
#help div { background: #F3F4EF; color: #1B1F1D; border-radius: 16px; padding: 28px 36px; font: 18px/1.9 "Noto Sans TC", system-ui, sans-serif; }
#help kbd { display: inline-block; min-width: 28px; text-align: center; background: #DDE2D8; border-radius: 6px; padding: 0 8px; margin-right: 10px; font-family: inherit; }
@media print {
  @page { size: 1920px 1080px; margin: 0; }
  html, body { overflow: visible; height: auto; background: none; }
  #stage { position: static; transform: none !important; width: auto; height: auto; }
  #stage > section { position: relative; display: flex !important; page-break-after: always; break-after: page; }
  .a-piece, .a-label, .a-1, .a-2, .a-3 { animation: none !important; }
  #hud, #progress, #notes, #help, #blackout { display: none !important; }
}
"""

VIEWER_HTML = """
<div id="progress"></div>
<div id="notes"><div class="meta"><span id="n-count"></span><span id="n-timer">00:00</span><span>N 關閉備註</span></div><div id="n-text"></div></div>
<div id="blackout"></div>
<div id="help"><div>
<b>上台簡報快捷鍵</b><br>
<kbd>→</kbd><kbd>空白</kbd>下一頁（簡報筆也可用）<br>
<kbd>←</kbd>上一頁<br>
<kbd>F</kbd>全螢幕<br>
<kbd>N</kbd>顯示／隱藏講者備註與計時<br>
<kbd>B</kbd>黑屏（再按一次回來）<br>
<kbd>Home</kbd><kbd>End</kbd>第一頁／最後一頁<br>
<kbd>?</kbd>顯示／隱藏這個說明
</div></div>
<div id="hud"><span id="count"></span><button id="prev" aria-label="上一頁">‹</button><button id="next" aria-label="下一頁">›</button><button id="fs" aria-label="全螢幕">⛶</button><button id="hl" aria-label="快捷鍵說明">?</button></div>
<script>
const stage = document.getElementById('stage');
const slides = [...stage.children].filter(e => e.tagName === 'SECTION');
const B = document.body;
let i = Math.max(0, Math.min(slides.length - 1, (parseInt(location.hash.replace('#slide-', '')) || 1) - 1));
const t0 = Date.now();
function fit() {
  const s = Math.min(innerWidth / 1920, innerHeight / 1080);
  stage.style.transform = `translate(-50%, -50%) scale(${s})`;
}
function show(n) {
  i = Math.max(0, Math.min(slides.length - 1, n));
  slides.forEach((s, k) => s.classList.toggle('active', k === i));
  document.getElementById('count').textContent = `${i + 1} / ${slides.length}`;
  document.getElementById('n-count').textContent = `第 ${i + 1} / ${slides.length} 頁`;
  const a = slides[i].querySelector('aside');
  document.getElementById('n-text').textContent = a ? a.textContent : '（這頁沒有備註）';
  document.getElementById('progress').style.width = `${(i + 1) / slides.length * 100}%`;
  history.replaceState(null, '', '#slide-' + (i + 1));
}
function fullscreen() {
  if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen?.();
}
setInterval(() => {
  const s = Math.floor((Date.now() - t0) / 1000);
  document.getElementById('n-timer').textContent = `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
}, 1000);
let idle;
function wake() { B.classList.remove('idle'); clearTimeout(idle); idle = setTimeout(() => B.classList.add('idle'), 2000); }
addEventListener('mousemove', wake);
addEventListener('resize', fit);
addEventListener('keydown', e => {
  const k = e.key;
  if (B.classList.contains('black') && k !== 'b' && k !== 'B' && k !== '.') { B.classList.remove('black'); return; }
  if (['ArrowRight', 'ArrowDown', 'PageDown', ' ', 'Enter'].includes(k)) { e.preventDefault(); show(i + 1); }
  else if (['ArrowLeft', 'ArrowUp', 'PageUp', 'Backspace'].includes(k)) { e.preventDefault(); show(i - 1); }
  else if (k === 'Home') show(0);
  else if (k === 'End') show(slides.length - 1);
  else if (k === 'f' || k === 'F') fullscreen();
  else if (k === 'n' || k === 'N') B.classList.toggle('show-notes');
  else if (k === 'b' || k === 'B' || k === '.') B.classList.toggle('black');
  else if (k === '?' || k === '/') B.classList.toggle('show-help');
  else if (k === 'Escape') B.classList.remove('show-help', 'show-notes', 'black');
});
document.getElementById('prev').onclick = () => show(i - 1);
document.getElementById('next').onclick = () => show(i + 1);
document.getElementById('fs').onclick = fullscreen;
document.getElementById('hl').onclick = () => B.classList.toggle('show-help');
let x0 = null;
addEventListener('touchstart', e => x0 = e.touches[0].clientX);
addEventListener('touchend', e => { if (x0 === null) return; const d = e.changedTouches[0].clientX - x0; if (Math.abs(d) > 40) show(i + (d < 0 ? 1 : -1)); x0 = null; });
fit(); show(i); wake();
</script>
"""


def main():
    css = (SRC / "deck.css").read_text(encoding="utf-8")
    order = [l.strip() for l in (SRC / "order.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    slides = "\n".join((SRC / "slides" / f"{n}.html").read_text(encoding="utf-8").strip() for n in order)
    for a, b in {**ASSETS, **ALTS}.items():
        slides = slides.replace(a, b)
    title = "黃裕棻 Naomi Huang｜自我介紹"
    page = f"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+TC:wght@700;900&family=Noto+Sans+TC:wght@400;500;700&family=LXGW+WenKai+TC:wght@400;700&display=swap">
<style>
{css}
{VIEWER_CSS}
</style>
</head>
<body>
<div id="stage">
{slides}
</div>
{VIEWER_HTML}
</body>
</html>
"""
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"built index.html with {len(order)} slides")


if __name__ == "__main__":
    main()
