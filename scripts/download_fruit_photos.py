"""Download real fruit photographs into assets/fruits/ (one command, run locally).

From the repository root:

    pip install -r requirements.txt
    python scripts/download_fruit_photos.py

What it does
  * Reads data/fruits_catalog.json and downloads one photograph per fruit from
    Wikimedia Commons (the configured `photo_url`; if that file is missing it
    searches Commons for a suitable photo of the fruit instead).
  * Saves every photo as a uniform 4:3 JPEG (assets/fruits/<name>.jpg) so the
    fruit cards line up neatly.
  * Downloads the hero banner photo to assets/hero.jpg.
  * Writes author / licence / source for every photo to
    assets/fruits/photo_credits.json and updates data/fruits_catalog.json.

Options
  --force   re-download photos that already exist
  --only X  only process fruits whose name contains X (e.g. --only mango)

After it finishes, commit assets/, data/fruits_catalog.json and push.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from io import BytesIO
from pathlib import Path
from urllib.parse import unquote, urlparse

import requests
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "fruits_catalog.json"
OUTPUT_DIR = ROOT / "assets" / "fruits"
CREDITS_FILE = OUTPUT_DIR / "photo_credits.json"
HERO_FILE = ROOT / "assets" / "hero.jpg"
HERO_TITLE = "File:Pakistan Orange Seller.jpg"
API = "https://commons.wikimedia.org/w/api.php"
CARD_SIZE = (900, 675)  # 4:3

SESSION = requests.Session()
SESSION.headers.update({
    "User-Agent": "PakistanFruitExportSimulator/1.1 "
                  "(https://github.com/rebiyamalik/mango-export-loss-simulator; educational project)"
})

# Better search words than the display names (used only if photo_url fails).
SEARCH_TERMS = {
    "Kinnow / Citrus": "Kinnow mandarin fruit",
    "Ber (Indian Jujube)": "Ziziphus mauritiana fruit",
    "Dates": "date palm fruit dates",
    "Fig": "fig fruit Ficus carica",
    "Guava": "guava fruit",
    "Muskmelon": "muskmelon cantaloupe fruit",
    "Loquat": "loquat fruit Eriobotrya",
    "Lychee": "lychee fruit",
    "Persimmon": "persimmon fruit",
    "Pomegranate": "pomegranate fruit",
}


def http_get(url: str, **kwargs) -> requests.Response:
    """GET with retries (Wikimedia sometimes answers 429 when busy)."""
    last_error: Exception | None = None
    for attempt in range(4):
        try:
            response = SESSION.get(url, timeout=45, **kwargs)
            if response.status_code == 429:
                time.sleep(3 * (attempt + 1))
                continue
            response.raise_for_status()
            return response
        except requests.RequestException as exc:  # network hiccup: wait and retry
            last_error = exc
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"download failed: {last_error}")


def plain(extmetadata: dict, key: str) -> str:
    value = extmetadata.get(key, {}).get("value", "")
    return re.sub(r"<[^>]+>", "", str(value)).strip()


def info_from_page(page: dict) -> dict | None:
    info = (page.get("imageinfo") or [{}])[0]
    image_url = info.get("thumburl") or info.get("url")
    mime = info.get("mime", "")
    if not image_url or mime not in ("image/jpeg", "image/png", "image/webp"):
        return None
    ext = info.get("extmetadata") or {}
    return {
        "title": page.get("title", ""),
        "image_url": image_url,
        "source_page": info.get("descriptionurl", ""),
        "author": plain(ext, "Artist") or "Author not listed on Commons file page",
        "license": plain(ext, "LicenseShortName") or "See source page for licence",
        "license_url": plain(ext, "LicenseUrl"),
    }


IMAGEINFO = {"prop": "imageinfo", "iiprop": "url|extmetadata|mime|size", "iiurlwidth": 1200}


def find_by_title(title: str) -> dict | None:
    params = {"action": "query", "format": "json", "titles": title, **IMAGEINFO}
    pages = http_get(API, params=params).json().get("query", {}).get("pages", {})
    page = next(iter(pages.values()), {})
    if not page or "missing" in page:
        return None
    return info_from_page(page)


def find_by_search(term: str) -> dict | None:
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"filetype:bitmap {term}", "gsrnamespace": 6, "gsrlimit": 12,
        **IMAGEINFO,
    }
    pages = http_get(API, params=params).json().get("query", {}).get("pages", {})
    for page in sorted(pages.values(), key=lambda p: p.get("index", 999)):
        info = (page.get("imageinfo") or [{}])[0]
        if info.get("width", 0) < 600 or info.get("height", 0) < 450:
            continue
        found = info_from_page(page)
        if found:
            return found
    return None


def title_from_photo_url(photo_url: str) -> str | None:
    parsed = urlparse(photo_url)
    if "wikimedia.org" not in parsed.netloc.lower():
        return None
    path = unquote(parsed.path)
    match = re.search(r"/Special:FilePath/(.+)$", path, flags=re.I)
    name = match.group(1) if match else path.rsplit("/", 1)[-1]
    return "File:" + name.replace("_", " ")


def download_image(found: dict) -> Image.Image:
    response = http_get(found["image_url"])
    image = Image.open(BytesIO(response.content))
    image.load()
    image = ImageOps.exif_transpose(image)
    if image.width < 300 or image.height < 220:
        raise ValueError(f"image too small: {image.size}")
    return image.convert("RGB")


def save_card(image: Image.Image, destination: Path) -> None:
    card = ImageOps.fit(image, CARD_SIZE, Image.LANCZOS, centering=(0.5, 0.5))
    destination.parent.mkdir(parents=True, exist_ok=True)
    card.save(destination, "JPEG", quality=85, optimize=True)
    with Image.open(destination) as check:
        check.verify()


def process_fruit(name: str, record: dict) -> tuple[dict, str]:
    stem = Path(str(record.get("image") or "")).stem or re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    destination = OUTPUT_DIR / f"{stem}.jpg"
    found = None
    method = "configured link"
    title = title_from_photo_url(str(record.get("photo_url") or ""))
    if title:
        try:
            found = find_by_title(title)
        except Exception:
            found = None
    if not found:
        method = "Commons search"
        found = find_by_search(SEARCH_TERMS.get(name, f"{name} fruit"))
    if not found:
        raise ValueError("no suitable photograph found on Wikimedia Commons")
    save_card(download_image(found), destination)
    credit = {
        "file": destination.relative_to(ROOT).as_posix(),
        "source_page": found["source_page"],
        "author": found["author"],
        "license": found["license"],
        "license_url": found["license_url"],
    }
    return credit, method


def download_hero() -> None:
    try:
        found = find_by_title(HERO_TITLE)
        if not found:
            print("[SKIP] hero banner photo not found (the page will use a green gradient)")
            return
        image = download_image(found)
        if image.width > 1400:
            image = image.resize((1400, round(image.height * 1400 / image.width)), Image.LANCZOS)
        HERO_FILE.parent.mkdir(parents=True, exist_ok=True)
        image.save(HERO_FILE, "JPEG", quality=80, optimize=True)
        print(f"[OK]   hero banner -> {HERO_FILE.relative_to(ROOT).as_posix()}")
    except Exception as exc:
        print(f"[SKIP] hero banner: {exc} (the page will use a green gradient)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Download local fruit photographs.")
    parser.add_argument("--force", action="store_true", help="re-download existing photos")
    parser.add_argument("--only", default="", help="only fruits whose name contains this text")
    args = parser.parse_args()

    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    credits = {}
    if CREDITS_FILE.is_file():
        try:
            credits = json.loads(CREDITS_FILE.read_text(encoding="utf-8")) or {}
        except json.JSONDecodeError:
            credits = {}

    done, failed = 0, []
    for name, record in catalog.items():
        if args.only and args.only.lower() not in name.lower():
            continue
        stem = Path(str(record.get("image") or "")).stem
        existing = OUTPUT_DIR / f"{stem}.jpg"
        if existing.is_file() and name in credits and not args.force:
            print(f"[OK]   {name}: already downloaded")
            done += 1
            continue
        try:
            credit, method = process_fruit(name, record)
            credits[name] = credit
            record["image"] = credit["file"]
            record["image_type"] = "photograph"
            record["image_credit"] = f"{credit['author']} · {credit['license']} · {credit['source_page']}"
            print(f"[OK]   {name}: {credit['file']} ({method})")
            done += 1
            time.sleep(0.6)  # be polite to Wikimedia
        except Exception as exc:
            failed.append((name, str(exc)))
            print(f"[FAIL] {name}: {exc}")

    if not args.only:
        download_hero()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    CATALOG.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    CREDITS_FILE.write_text(json.dumps(credits, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"\nPhotographs ready: {done} of {len(catalog)}")
    if failed:
        print("Not downloaded (the app shows the built-in illustration for these):")
        for name, reason in failed:
            print(f"  - {name}: {reason}")
        print("Run the script again later, or try:  python scripts/download_fruit_photos.py --only <fruit>")
    print("Next: git add assets data/fruits_catalog.json && git commit -m 'Add fruit photos' && git push")
    return 0 if done else 1


if __name__ == "__main__":
    sys.exit(main())
