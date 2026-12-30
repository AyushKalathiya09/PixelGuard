"""
components.py - HTML building blocks for the Streamlit app.

No leading indentation in the markup: Markdown would show it as a code block.
"""

import base64
import html
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(ROOT, "assets", "logo.png")


def logo_b64() -> str:
    if not os.path.isfile(LOGO_PATH):
        return ""
    with open(LOGO_PATH, "rb") as f:
        return base64.b64encode(f.read()).decode()


def hero(logo: str) -> str:
    img = f'<img class="pg-logo" src="data:image/png;base64,{logo}" alt="PixelGuard">' if logo else ""
    chips = "".join(f'<span class="pg-chip">{c}</span>' for c in (
        "Error Level Analysis", "Copy-Move Detection", "JPEG Ghosts", "Content Credentials", "Reports"))
    return (f'<div class="pg-hero">{img}<h1>PixelGuard</h1>'
            f'<p>Screen photos for cloned, pasted and re-compressed regions.</p>'
            f'<div class="pg-chips">{chips}</div></div>')


def steps() -> str:
    items = (("Upload", "Add a photo, or try one of the bundled samples."),
             ("Scan", "Compression error and repeated features are checked."),
             ("Inspect", "Drag the compare slider over the flagged regions."),
             ("Report", "Download the findings with the file's SHA-256."))
    cards = "".join(f'<div class="pg-card"><div class="pg-num">{i}</div><b>{t}</b><span>{d}</span></div>'
                    for i, (t, d) in enumerate(items, 1))
    return f'<div class="pg-cards">{cards}</div>'


def scanning(uri: str) -> str:
    return f'<div class="pg-scan"><img src="{uri}" alt="Scanning"></div>'


VERDICTS = {
    "TAMPERED": ("Tampering Detected", "bad", "!"),
    "REVIEW": ("Needs Review", "review", "?"),
    "AUTHENTIC": ("No Signs Found", "", "&#10003;"),
}


def verdict(result: dict) -> str:
    title, css, mark = VERDICTS[result["verdict"]]
    reasons = result["reasons"] or ["No detection rule fired. This does not prove the image is untouched."]
    if result["verdict"] == "REVIEW":
        reasons = reasons + ["Compression evidence only. Texture and sharp edges can cause it, so check by eye."]
    items = "".join(f"<li>{html.escape(r)}</li>" for r in reasons)
    return (f'<div class="pg-verdict {css}">'
            f'<div class="pg-badge">{mark}</div>'
            f'<div class="body"><h2>{title}</h2><ul>{items}</ul></div>'
            f'<div class="pg-stats"><div class="pg-stat"><strong>{result["tampered_ratio"]:.2%}</strong><small>Flagged area</small></div>'
            f'<div class="pg-stat"><strong>{result["num_matches"]}</strong><small>Matches</small></div></div></div>')


def compare_slider(before_uri: str, after_uri: str, label: str) -> str:
    """Draggable before/after view, rendered in its own frame."""
    return f"""<!DOCTYPE html><html><head><style>
body{{margin:0;font-family:Inter,Arial,sans-serif;text-align:center}}
.box{{position:relative;display:inline-block;max-width:100%;border-radius:14px;overflow:hidden;user-select:none}}
.box img{{display:block;max-width:100%;max-height:520px}}
.top{{position:absolute;inset:0;width:100%;height:100%;clip-path:inset(0 0 0 50%)}}
.line{{position:absolute;top:0;bottom:0;left:50%;width:3px;margin-left:-1px;background:#FF6F5E;box-shadow:0 0 12px #FF6F5E}}
.knob{{position:absolute;top:50%;left:50%;width:36px;height:36px;margin:-18px;border-radius:50%;background:#FF6F5E;color:#fff;line-height:36px;font-weight:700}}
.tag{{position:absolute;top:10px;padding:4px 12px;border-radius:50px;background:#0E4F4A;color:#F1EEE8;font-size:12px;font-weight:600}}
input{{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:ew-resize}}
</style></head><body><div class="box">
<img src="{before_uri}" alt="Original">
<img class="top" id="top" src="{after_uri}" alt="{label}">
<div class="line" id="line"></div><div class="knob" id="knob">&#8596;</div>
<span class="tag" style="left:10px">Original</span><span class="tag" style="right:10px">{label}</span>
<input type="range" min="0" max="100" value="50" aria-label="Compare position"
oninput="top_.style.clipPath='inset(0 0 0 '+this.value+'%)';line.style.left=knob.style.left=this.value+'%'">
</div><script>const top_=document.getElementById('top'),line=document.getElementById('line'),knob=document.getElementById('knob');</script>
</body></html>"""


def magnifier(uri: str) -> str:
    """Image with a lens that follows the pointer or finger."""
    return f"""<!DOCTYPE html><html><head><style>
body{{margin:0;text-align:center;font-family:Inter,Arial,sans-serif}}
.box{{position:relative;display:inline-block;max-width:100%;touch-action:none;cursor:crosshair}}
.box img{{display:block;max-width:100%;max-height:520px;border-radius:14px}}
.lens{{position:absolute;width:170px;height:170px;border-radius:50%;border:3px solid #FF6F5E;display:none;
pointer-events:none;background-repeat:no-repeat;image-rendering:pixelated;box-shadow:0 8px 24px rgba(14,79,74,.35)}}
p{{color:#0E4F4A;font-size:13px;margin:8px 0 0}}
</style></head><body><div class="box" id="box"><img id="img" src="{uri}" alt="Image to magnify"><div class="lens" id="lens"></div></div>
<p>Move over the image to magnify it 4&times;.</p>
<script>
const box=document.getElementById('box'),img=document.getElementById('img'),lens=document.getElementById('lens'),Z=4;
box.addEventListener('pointermove',e=>{{const r=img.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top,R=85;
if(x<0||y<0||x>r.width||y>r.height){{lens.style.display='none';return;}}
lens.style.display='block';
lens.style.left=Math.min(Math.max(x-R,0),Math.max(r.width-170,0))+'px';
lens.style.top=Math.min(Math.max(y-R,0),Math.max(r.height-170,0))+'px';
lens.style.backgroundImage='url('+img.src+')';
lens.style.backgroundSize=(r.width*Z)+'px '+(r.height*Z)+'px';
lens.style.backgroundPosition=(R-3-x*Z)+'px '+(R-3-y*Z)+'px';}});
box.addEventListener('pointerleave',()=>lens.style.display='none');
</script></body></html>"""
