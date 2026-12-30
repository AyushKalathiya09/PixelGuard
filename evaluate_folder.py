"""
evaluate_folder.py - Measure PixelGuard on any dataset laid out as two folders.

    python evaluate_folder.py --authentic path/to/originals --tampered path/to/forged

Works with CASIA, Columbia or your own photos once you have downloaded them.
"""

import argparse
import contextlib
import io
import os

from main import analyze_image

EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff")


def images_in(folder: str) -> list:
    return sorted(os.path.join(root, name)
                  for root, _, names in os.walk(folder)
                  for name in names if name.lower().endswith(EXTENSIONS))


def verdicts(paths: list) -> list:
    found = []
    for path in paths:
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                found.append(analyze_image(path)["verdict"])
        except Exception as error:
            print(f"skipped {path}: {error}")
    return found


def summarise(authentic: list, tampered: list, positive: tuple) -> dict:
    """Image-level figures when *positive* verdicts count as detections."""
    tp = sum(v in positive for v in tampered)
    fp = sum(v in positive for v in authentic)
    total = len(authentic) + len(tampered)
    return {"accuracy": (tp + len(authentic) - fp) / total if total else 0.0,
            "recall": tp / len(tampered) if tampered else 0.0,
            "false_positive_rate": fp / len(authentic) if authentic else 0.0,
            "tp": tp, "fn": len(tampered) - tp, "fp": fp, "tn": len(authentic) - fp}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--authentic", required=True, help="Folder of untouched images")
    parser.add_argument("--tampered", required=True, help="Folder of forged images")
    args = parser.parse_args()

    authentic = verdicts(images_in(args.authentic))
    tampered = verdicts(images_in(args.tampered))
    if not authentic or not tampered:
        parser.error("both folders need at least one readable image")

    print(f"{len(authentic)} authentic, {len(tampered)} tampered")
    for label, positive in (("TAMPERED only", ("TAMPERED",)),
                            ("TAMPERED or REVIEW", ("TAMPERED", "REVIEW"))):
        r = summarise(authentic, tampered, positive)
        print(f"{label:20s} accuracy {r['accuracy']:.1%}  recall {r['recall']:.1%}  "
              f"false positives {r['false_positive_rate']:.1%}  "
              f"(TP={r['tp']} FN={r['fn']} FP={r['fp']} TN={r['tn']})")


if __name__ == "__main__":
    main()
