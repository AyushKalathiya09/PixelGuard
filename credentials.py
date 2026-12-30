"""
credentials.py - Read C2PA Content Credentials, the signed record of where an
image came from and how it was edited.

A missing record proves nothing: most images have none, and re-saving or
screenshotting removes it.
"""

import io
import json

try:
    from c2pa import Reader
except Exception:  # library missing or its native part fails to load
    Reader = None

MIME = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
        ".tif": "image/tiff", ".tiff": "image/tiff"}


def summarise(store: dict, state: str) -> dict:
    """Pick the readable parts of a manifest store."""
    manifest = store.get("manifests", {}).get(store.get("active_manifest"), {})
    actions = []
    for assertion in manifest.get("assertions", []):
        if str(assertion.get("label", "")).startswith("c2pa.actions"):
            for action in assertion.get("data", {}).get("actions", []):
                agent = action.get("softwareAgent", "")
                if isinstance(agent, dict):
                    agent = agent.get("name", "")
                source = str(action.get("digitalSourceType", "")).rsplit("/", 1)[-1]
                actions.append(" - ".join(str(p) for p in (action.get("action"), agent, source) if p))
    signature = manifest.get("signature_info") or {}
    generator = manifest.get("claim_generator_info") or [{}]
    return {
        "status": "present",
        "state": state or "Unknown",
        "issuer": signature.get("issuer", "unknown"),
        "tool": manifest.get("claim_generator") or generator[0].get("name", "unknown"),
        "actions": actions,
        "ai_generated": any("trainedAlgorithmicMedia" in a or "TrainedAlgorithmicMedia" in a for a in actions),
    }


def read_credentials(data: bytes, suffix: str) -> dict:
    """
    Return {"status": "present" | "none" | "unsupported" | "error", ...}.
    """
    mime = MIME.get(suffix.lower())
    if Reader is None or mime is None:
        return {"status": "unsupported"}
    try:
        with Reader(mime, io.BytesIO(data)) as reader:
            return summarise(json.loads(reader.json()), str(reader.get_validation_state() or ""))
    except Exception as error:
        if "ManifestNotFound" in f"{type(error).__name__} {error}":
            return {"status": "none"}
        return {"status": "error", "detail": str(error)[:200]}
