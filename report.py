"""
report.py - Build downloadable JSON, HTML and CSV reports.
"""

import base64
import csv
import html
import io
import json
from datetime import datetime, timezone

import cv2
import numpy as np


def png_bytes(image: np.ndarray) -> bytes:
    """Encode an RGB or grayscale array as PNG."""
    if image.ndim == 3:
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    return cv2.imencode(".png", image)[1].tobytes()


def data_uri(image: np.ndarray, max_side: int = 900) -> str:
    """Downscaled JPEG data URI, for embedding in HTML."""
    h, w = image.shape[:2]
    scale = min(1.0, max_side / max(h, w))
    if scale < 1.0:
        image = cv2.resize(image, (max(1, int(w * scale)), max(1, int(h * scale))),
                           interpolation=cv2.INTER_AREA)
    if image.ndim == 3:
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    encoded = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 85])[1]
    return "data:image/jpeg;base64," + base64.b64encode(encoded.tobytes()).decode()


def build_record(filename: str, sha256: str, result: dict, params: dict, meta: dict) -> dict:
    """Plain-data summary of one analysis."""
    return {
        "tool": "PixelGuard",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "file": filename,
        "sha256": sha256,
        "verdict": result["verdict"],
        "reasons": result["reasons"],
        "tampered_ratio": round(float(result["tampered_ratio"]), 4),
        "copy_move_matches": int(result["num_matches"]),
        "parameters": params,
        "metadata": meta,
    }


def to_json(record: dict) -> str:
    return json.dumps(record, indent=2)


def to_html(record: dict, result: dict) -> str:
    """Self-contained report. All file-derived text is escaped."""
    esc = lambda value: html.escape(str(value))
    rows = "".join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in (
        ("File", record["file"]),
        ("SHA-256", record["sha256"]),
        ("Generated (UTC)", record["generated_utc"]),
        ("Flagged area", f"{record['tampered_ratio']:.2%}"),
        ("Copy-move matches", record["copy_move_matches"]),
        *record["parameters"].items(),
        *record["metadata"]["info"].items(),
        *record["metadata"]["exif"].items(),
        ("Content Credentials", record["metadata"].get("credentials", {}).get("status", "not checked")),
    ))
    findings = record["reasons"] or ["No detection rule fired."]
    findings = "".join(f"<li>{esc(r)}</li>" for r in findings + record["metadata"]["notes"])
    figures = "".join(
        f'<figure><img src="{data_uri(result[key])}" alt="{label}"><figcaption>{label}</figcaption></figure>'
        for key, label in (("original", "Original"), ("overlay", "Flagged regions"),
                           ("ela_image", "Error level analysis"), ("cm_vis", "Copy-move matches")))
    accent = "#0E4F4A" if record["verdict"] == "AUTHENTIC" else "#FF6F5E"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>PixelGuard report</title><style>
body{{font-family:Inter,Arial,sans-serif;background:#F1EEE8;color:#0E4F4A;max-width:900px;margin:30px auto;padding:0 20px}}
h1{{border-bottom:4px solid #FF6F5E;padding-bottom:8px}} h2{{color:{accent}}}
table{{border-collapse:collapse;width:100%}} th,td{{border:1px solid #E5E0D8;padding:6px 10px;text-align:left;word-break:break-all;background:#FAF8F5}}
figure{{display:inline-block;width:48%;margin:1%;vertical-align:top}} img{{width:100%;border-radius:8px}}
</style></head><body>
<h1>PixelGuard analysis report</h1>
<h2>Verdict: {esc(record["verdict"])}</h2>
<ul>{findings}</ul>
{figures}
<table>{rows}</table>
<p><small>Automated screening result. It is not proof; a qualified examiner should review it.</small></p>
</body></html>"""


def to_csv(rows: list) -> str:
    """CSV for batch results; text cells cannot start a spreadsheet formula."""
    if not rows:
        return ""
    safe = lambda v: "'" + v if isinstance(v, str) and v.startswith(("=", "+", "-", "@")) else v
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows({k: safe(v) for k, v in row.items()} for row in rows)
    return out.getvalue()
