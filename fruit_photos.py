"""Local fruit-photo helpers used by App.py.

Downloads real Wikimedia Commons photographs once and stores them in
assets/fruits. The app can still start if a photo download fails.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
CREDITS_RELATIVE = Path("assets") / "fruits" / "photo_credits.json"


def _safe_log(log, message):
    if callable(log):
        try:
            log(message)
        except Exception:
            pass


def load_credits(root: Path | str = ROOT) -> dict:
    path = Path(root) / CREDITS_RELATIVE
    try:
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except (OSError, json.JSONDecodeError):
        return {}


def credit_text(credit: dict | None) -> str:
    if not credit:
        return "Photograph: Wikimedia Commons"
    author = credit.get("author") or "Author not listed"
    license_name = credit.get("license") or "See source page"
    source = credit.get("source_page") or ""
    return f"{author} · {license_name}" + (f" · {source}" if source else "")


def _image_candidates(root: Path, record: dict, name: str):
    configured = Path(str(record.get("image") or ""))
    stem = configured.stem if configured.suffix else re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    folder = root / "assets" / "fruits"
    # Prefer downloaded photographs over old SVG illustrations.
    for suffix in (".jpg", ".jpeg", ".png", ".webp", ".JPG", ".PNG"):
        yield folder / f"{stem}{suffix}"
    if configured.suffix:
        candidate = root / configured
        if candidate.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
            yield candidate


def find_photo(root: Path | str, name: str, record: dict):
    root = Path(root)
    for candidate in _image_candidates(root, record, name):
        if candidate.is_file() and candidate.stat().st_size > 1024:
            try:
                with Image.open(candidate) as image:
                    image.verify()
                return candidate
            except Exception:
                continue
    return None


def ensure_photos(fruits: dict, root: Path | str = ROOT, log=None) -> None:
    """Download missing fruit photos; individual failures never prevent app startup."""
    root = Path(root)
    folder = root / "assets" / "fruits"
    folder.mkdir(parents=True, exist_ok=True)
    credits = load_credits(root)
    catalog_path = root / "data" / "fruits_catalog.json"

    # Reuse the repository's downloader so source metadata and image processing
    # stay consistent with the manual download script.
    try:
        from scripts.download_fruit_photos import process_fruit
    except Exception as exc:
        _safe_log(log, f"Photo downloader unavailable: {exc}")
        return

    changed = False
    for name, record in fruits.items():
        if find_photo(root, name, record) is not None:
            continue
        try:
            credit, method = process_fruit(name, record)
            credits[name] = credit
            record["image"] = credit["file"]
            record["image_type"] = "photograph"
            record["image_credit"] = credit_text(credit)
            changed = True
            _safe_log(log, f"Downloaded {name} photograph ({method}).")
        except Exception as exc:
            _safe_log(log, f"Could not download {name} photograph: {exc}")

    if changed:
        try:
            catalog_path.write_text(
                json.dumps(fruits, ensure_ascii=False, indent=2) + "\\n",
                encoding="utf-8",
            )
        except OSError as exc:
            _safe_log(log, f"Could not update fruit catalog: {exc}")
    try:
        (folder / "photo_credits.json").write_text(
            json.dumps(credits, ensure_ascii=False, indent=2) + "\\n",
            encoding="utf-8",
        )
    except OSError as exc:
        _safe_log(log, f"Could not save photo credits: {exc}")


def download_hero(root: Path | str = ROOT, log=None) -> None:
    """Download the optional hero photograph using the existing Commons script."""
    try:
        from scripts.download_fruit_photos import download_hero as _download_hero
        _download_hero()
    except Exception as exc:
        _safe_log(log, f"Hero photo unavailable: {exc}")
