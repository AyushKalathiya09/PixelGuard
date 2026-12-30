"""
app.py  -  Streamlit GUI for Digital Image Tampering & Forgery Detection.

Run with:
    streamlit run app.py
"""

import glob
import io
import os
import tempfile

import numpy as np
import streamlit as st
from PIL import Image

import components as ui
import report
from credentials import read_credentials
from forensics import jpeg_ghosts, luminance_gradient, thumbnail_check
from main import analyze_image
from metadata import read_metadata, sha256_of
from noise import noise_map
from theme import CUSTOM_CSS

TYPES = ["jpg", "jpeg", "png", "bmp", "tiff"]

# Only "Balanced" is the benchmarked setting.
PRESETS = {
    "Balanced": {"ela_quality": 90, "ratio": 0.60, "min_matches": 5, "ratio_threshold": 0.075},
    "Sensitive": {"ela_quality": 90, "ratio": 0.70, "min_matches": 4, "ratio_threshold": 0.050},
    "Strict": {"ela_quality": 90, "ratio": 0.55, "min_matches": 10, "ratio_threshold": 0.120},
}


@st.cache_data(show_spinner=False, max_entries=6)
def ghost_views(image):
    return jpeg_ghosts(image)


@st.cache_data(show_spinner=False, max_entries=12)
def run_analysis(data: bytes, suffix: str, params: dict) -> dict:
    """Analyse image bytes through a temporary file, which is always removed."""
    fd, path = tempfile.mkstemp(suffix=suffix)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        result = analyze_image(path, **params)
    finally:
        os.unlink(path)
    result["noise"] = noise_map(result["original"])
    return result


def apply_preset():
    for key, value in PRESETS[st.session_state.preset].items():
        st.session_state[key] = value


def sidebar(logo: str) -> dict:
    with st.sidebar:
        if logo:
            st.markdown(f'<div style="text-align:center"><img class="pg-logo" style="width:54px;height:54px" '
                        f'src="data:image/png;base64,{logo}" alt="PixelGuard"></div>', unsafe_allow_html=True)
        st.markdown("### Analysis settings")
        for key, value in PRESETS["Balanced"].items():
            st.session_state.setdefault(key, value)
        st.radio("Preset", list(PRESETS), key="preset", on_change=apply_preset,
                 help="Balanced is the only preset measured on the benchmark.")
        st.slider("ELA Quality", 50, 100, key="ela_quality",
                  help="JPEG re-save quality for ELA.")
        st.slider("Match Ratio", 0.30, 0.90, step=0.05, key="ratio",
                  help="Lowe's ratio test. Lower = stricter matching.")
        st.slider("Min Copy-Move Matches", 3, 30, key="min_matches",
                  help="Matched pairs needed to flag copy-move.")
        st.slider("Tampered Area Threshold", 0.010, 0.200, step=0.005, format="%.3f", key="ratio_threshold",
                  help="Fraction of flagged pixels needed to flag the image.")
        st.markdown("---")
        st.caption("Images are processed on the machine running this app.")
    return {key: st.session_state[key] for key in PRESETS["Balanced"]}


def sample_files() -> dict:
    found = {}
    for folder in ("authentic", "tampered", "synthetic"):
        for path in sorted(glob.glob(os.path.join(ui.ROOT, "dataset", folder, "*.jpg"))):
            found[f"{folder} / {os.path.basename(path)}"] = path
    return found


def pick_image():
    """Return (name, bytes) from the uploader or a bundled sample, else None."""
    left, right = st.columns([2, 1], vertical_alignment="bottom")
    with left:
        uploaded = st.file_uploader("Upload an image", type=TYPES)
    with right:
        samples = sample_files()
        choice = st.selectbox("Or try a sample", list(samples), index=None, placeholder="Choose a sample")
    if uploaded is not None:
        return uploaded.name, uploaded.getvalue()
    if choice:
        with open(samples[choice], "rb") as f:
            return os.path.basename(samples[choice]), f.read()
    return None


def compare_view(result: dict):
    views = {"Flagged regions": "overlay", "Bounding boxes": "bbox_image",
             "ELA": "ela_image", "Noise map": "noise"}
    view = st.radio("Compare the original with", list(views), horizontal=True)
    st.iframe(ui.compare_slider(report.data_uri(result["original"]),
                                report.data_uri(result[views[view]]), view))


def detection_view(result: dict):
    view = st.radio("Detector output", ["ELA", "Copy-Move", "Masks"], horizontal=True)
    if view == "ELA":
        a, b = st.columns(2)
        a.image(result["ela_image"], caption="ELA (colour)", width="stretch")
        b.image(result["ela_gray"], caption="ELA (grayscale)", width="stretch", clamp=True)
        st.caption("Bright areas re-compress differently. Sharp edges and texture can also be bright.")
    elif view == "Copy-Move":
        a, b = st.columns(2)
        a.image(result["cm_vis"], caption=f"Matched pairs ({result['num_matches']})", width="stretch")
        b.image(result["cm_mask"], caption="Copy-move mask", width="stretch", clamp=True)
    else:
        a, b, c = st.columns(3)
        a.image(result["ela_mask"], caption="ELA mask", width="stretch", clamp=True)
        b.image(result["cm_mask"], caption="Copy-move mask", width="stretch", clamp=True)
        c.image(result["final_mask"], caption="Combined mask", width="stretch", clamp=True)


def inspect_view(result: dict):
    view = st.radio("Inspection tool", ["Magnifier", "Noise", "JPEG ghosts", "Luminance gradient"],
                    horizontal=True)
    if view == "Magnifier":
        st.iframe(ui.magnifier(report.data_uri(result["original"], max_side=1600)))
        return
    if view == "Noise":
        image, caption = result["noise"], "Local noise (teal low, coral high)"
        help_text = "A patch whose noise differs from similar surfaces is worth a closer look."
    elif view == "JPEG ghosts":
        quality = st.select_slider("Re-save quality", options=list(range(50, 96, 5)), value=75)
        image = ghost_views(result["original"])[quality]
        caption = f"Difference after re-saving at quality {quality}"
        help_text = ("Step through the qualities. A region that turns teal while similar surroundings stay "
                     "coral may have been saved at that quality before being pasted in.")
    else:
        image, caption = luminance_gradient(result["original"]), "Direction of brightness change"
        help_text = "Pasted objects often show lighting that runs differently from the rest of the scene."
    a, b = st.columns(2)
    a.image(result["original"], caption="Original", width="stretch")
    b.image(image, caption=caption, width="stretch")
    st.caption(help_text + " This view does not affect the verdict.")


def show_credentials(creds: dict):
    st.markdown("##### Content Credentials (C2PA)")
    status = creds["status"]
    if status == "present":
        st.info(f"Signed by **{creds['issuer']}** with {creds['tool']}. Check result: {creds['state']}.")
        st.caption("'Valid' means the signature is intact. It does not confirm the signer can be trusted.")
        if creds["ai_generated"]:
            st.warning("The record says AI generation was used.")
        for action in creds["actions"]:
            st.text(action)
    elif status == "none":
        st.caption("No credential found. Most images have none, so this proves nothing.")
    elif status == "unsupported":
        st.caption("Credentials cannot be read for this file type.")
    else:
        st.warning(f"A credential may be present but could not be read: {creds['detail']}")


def provenance_view(data: bytes, meta: dict, digest: str, creds: dict, thumb: dict):
    for note in meta["notes"]:
        st.warning(note)
    show_credentials(creds)
    st.markdown("##### Embedded thumbnail")
    if thumb["thumbnail"] is None:
        st.caption("The file has no embedded thumbnail.")
    else:
        if thumb["mismatch"]:
            st.warning("The thumbnail differs from the picture. It may have been edited after capture.")
        else:
            st.caption("The thumbnail matches the picture.")
        st.image(thumb["thumbnail"], width=200)
    st.markdown("##### File")
    st.code(digest, language=None, wrap_lines=True)
    st.table({"Property": list(meta["info"]) + list(meta["exif"]),
              "Value": [str(v) for v in (*meta["info"].values(), *meta["exif"].values())]})


def show_results(name: str, data: bytes, result: dict, params: dict):
    meta = read_metadata(data)
    digest = sha256_of(data)
    creds = read_credentials(data, os.path.splitext(name)[1])
    thumb = thumbnail_check(data)
    if thumb["mismatch"]:
        meta["notes"].append("The embedded thumbnail does not match the picture.")
    st.markdown(ui.verdict(result), unsafe_allow_html=True)

    compare, detection, inspect, provenance, export = st.tabs(
        ["Compare", "Detection", "Inspect", "Provenance", "Report"])
    with compare:
        compare_view(result)
    with detection:
        detection_view(result)
    with inspect:
        inspect_view(result)
    with provenance:
        provenance_view(data, meta, digest, creds, thumb)
    with export:
        record = report.build_record(name, digest, result, params, {**meta, "credentials": creds})
        stem = os.path.splitext(name)[0]
        a, b, c = st.columns(3)
        a.download_button("HTML report", report.to_html(record, result), f"{stem}_report.html",
                          "text/html", width="stretch")
        b.download_button("JSON data", report.to_json(record), f"{stem}_report.json",
                          "application/json", width="stretch")
        c.download_button("Overlay PNG", report.png_bytes(result["overlay"]), f"{stem}_overlay.png",
                          "image/png", width="stretch")


def single_tab(params: dict):
    picked = pick_image()
    if picked is None:
        st.markdown(ui.steps(), unsafe_allow_html=True)
        return
    name, data = picked
    suffix = os.path.splitext(name)[1].lower()
    if suffix == ".png":
        st.warning("ELA works best on JPEG images with compression history. PNG results are less reliable.")

    slot = st.empty()
    try:
        with Image.open(io.BytesIO(data)) as preview:
            thumb = preview.convert("RGB")
        thumb.thumbnail((600, 600))
        slot.markdown(ui.scanning(report.data_uri(np.array(thumb))), unsafe_allow_html=True)
        result = run_analysis(data, suffix, params)
    except Exception as e:
        slot.empty()
        st.error(f"Could not analyze this file: {e}")
        return
    slot.empty()
    show_results(name, data, result, params)


def batch_tab(params: dict):
    files = st.file_uploader("Upload several images", type=TYPES, accept_multiple_files=True, key="batch")
    if not files or not st.button(f"Analyze {len(files)} image(s)"):
        return
    rows = []
    bar = st.progress(0.0)
    for i, item in enumerate(files, 1):
        data = item.getvalue()
        try:
            result = run_analysis(data, os.path.splitext(item.name)[1].lower(), params)
            rows.append({"file": item.name, "verdict": result["verdict"],
                         "flagged_area_%": round(result["tampered_ratio"] * 100, 2),
                         "matches": result["num_matches"], "sha256": sha256_of(data)})
        except Exception as e:
            rows.append({"file": item.name, "verdict": f"ERROR: {e}",
                         "flagged_area_%": None, "matches": None, "sha256": sha256_of(data)})
        bar.progress(i / len(files), text=item.name)
    flagged = sum(r["verdict"] == "TAMPERED" for r in rows)
    review = sum(r["verdict"] == "REVIEW" for r in rows)
    st.markdown(f"**{flagged}** tampered and **{review}** to review, out of {len(rows)}.")
    st.dataframe(rows, width="stretch", hide_index=True)
    st.download_button("Download CSV", report.to_csv(rows), "pixelguard_batch.csv", "text/csv")


def about_tab():
    st.markdown(
        "#### What the verdict means\n"
        "- **Tampering Detected:** enough keypoints repeat elsewhere in the image (copy-move).\n"
        "- **Needs Review:** only compression evidence (flagged area or ELA cold spot), which is weaker.\n"
        "- **No Signs Found:** no rule fired. This does not prove the image is untouched.\n\n"
        "#### How far to trust it\n"
        "On all 220 MICC-F220 images with the Balanced preset, 108 of 110 forgeries were marked as tampered, "
        "and so were 7 of 110 originals. Another 4 originals were marked for review. That set contains "
        "copy-move forgeries only, so it says nothing about splicing. Noise, heavy recompression and "
        "downscaling weaken detection.")


def main():
    icon = Image.open(ui.LOGO_PATH) if os.path.isfile(ui.LOGO_PATH) else "🛡️"
    st.set_page_config(page_title="PixelGuard - Digital Forensics", page_icon=icon,
                       layout="wide", initial_sidebar_state="auto")
    logo = ui.logo_b64()
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    params = sidebar(logo)
    st.markdown(ui.hero(logo), unsafe_allow_html=True)

    single, batch, about = st.tabs(["Analyze", "Batch", "How it works"])
    with single:
        single_tab(params)
    with batch:
        batch_tab(params)
    with about:
        about_tab()


if __name__ == "__main__":
    main()
