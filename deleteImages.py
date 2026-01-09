"""
delete_images_by_date.py
Hapus gambar di folder tertentu berdasarkan tanggal (mtime atau EXIF).
Dependencies (opsional): pip install pillow send2trash
"""

import argparse
import os
from pathlib import Path
from datetime import datetime, date
import time
from typing import Optional, List
try:
    from send2trash import send2trash
except Exception:
    send2trash = None

try:
    from PIL import Image, ExifTags
except Exception:
    Image = None
    ExifTags = None

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".tif", ".webp"}


def parse_date(s: str) -> date:
    """Parse YYYY-MM-DD into date."""
    return datetime.strptime(s.strip(), "%Y-%m-%d").date()


def get_exif_date(path: Path) -> Optional[date]:
    if Image is None:
        return None
    try:
        img = Image.open(path)
        exif = img._getexif()
        if not exif:
            return None
        # find DateTimeOriginal tag
        tag_map = {v: k for k, v in ExifTags.TAGS.items()}
        for key_name in ("DateTimeOriginal", "DateTime", "DateTimeDigitized"):
            tag = tag_map.get(key_name)
            if tag and tag in exif:
                val = exif[tag]
                # format "YYYY:MM:DD HH:MM:SS"
                try:
                    dt = datetime.strptime(val, "%Y:%m:%d %H:%M:%S")
                    return dt.date()
                except Exception:
                    try:
                        return datetime.fromisoformat(val).date()
                    except Exception:
                        return None
        return None
    except Exception:
        return None


def file_date(path: Path, prefer_exif: bool) -> date:
    if prefer_exif:
        exif_d = get_exif_date(path)
        if exif_d:
            return exif_d
    # fallback to modification time
    ts = path.stat().st_mtime
    return datetime.fromtimestamp(ts).date()


def matches_target(d: date, single_dates: List[date], start: Optional[date], end: Optional[date]) -> bool:
    if single_dates and d in single_dates:
        return True
    if start and end and start <= d <= end:
        return True
    if start and not end and d == start:
        return True
    return False


def find_image_files(folder: Path, recursive: bool):
    if recursive:
        for p in folder.rglob("*"):
            if p.is_file() and p.suffix.lower() in IMAGE_EXTS:
                yield p
    else:
        for p in folder.iterdir():
            if p.is_file() and p.suffix.lower() in IMAGE_EXTS:
                yield p


def main():
    p = argparse.ArgumentParser(description="Hapus gambar di folder berdasarkan tanggal (YYYY-MM-DD).")
    p.add_argument("-f", "--folder", required=True, help="Path folder target")
    p.add_argument("-d", "--date", help="Tanggal tunggal atau beberapa (pisah koma) dalam format YYYY-MM-DD. Contoh: 2025-01-01,2025-01-03")
    p.add_argument("--start", help="Start date (YYYY-MM-DD) untuk rentang")
    p.add_argument("--end", help="End date (YYYY-MM-DD) untuk rentang")
    p.add_argument("--use-exif", action="store_true", help="Coba gunakan EXIF DateTimeOriginal bila tersedia (jika pillow terinstall)")
    p.add_argument("-r", "--recursive", action="store_true", help="Include subfolders")
    p.add_argument("--dry-run", action="store_true", help="Jangan hapus, hanya tampilkan file yang akan dihapus")
    p.add_argument("--trash", action="store_true", help="Pindahkan ke Recycle Bin/Trash (pakai send2trash). Jika tidak tersedia, akan fallback ke os.remove")
    p.add_argument("--yes", action="store_true", help="Jangan tanya konfirmasi, langsung hapus (gunakan dengan hati-hati)")
    args = p.parse_args()

    folder = Path(args.folder).expanduser()
    if not folder.exists() or not folder.is_dir():
        print("Folder tidak ada atau bukan folder:", folder)
        return

    single_dates = []
    start = end = None
    if args.date:
        for part in args.date.split(","):
            part = part.strip()
            if not part:
                continue
            single_dates.append(parse_date(part))
    if args.start:
        start = parse_date(args.start)
    if args.end:
        end = parse_date(args.end)

    if not single_dates and not start:
        print("Harus menspesifikasikan --date atau --start (dengan --end opsional).")
        return

    matches = []
    for file in find_image_files(folder, args.recursive):
        try:
            fd = file_date(file, args.use_exif)
        except Exception:
            continue
        if matches_target(fd, single_dates, start, end):
            matches.append((file, fd))

    if not matches:
        print("Tidak ada file yang cocok.")
        return

    print(f"Ditemukan {len(matches)} file gambar yang cocok.")
    for f, fd in matches:
        print(fd.isoformat(), "-", f)

    if args.dry_run:
        print("Dry-run: tidak ada file yang dihapus.")
        return

    if not args.yes:
        ans = input("Lanjutkan penghapusan? ketik 'yes' untuk melanjutkan: ").strip().lower()
        if ans != "yes":
            print("Dibatalkan.")
            return

    deleted = 0
    failed = 0
    for f, _ in matches:
        try:
            if args.trash and send2trash:
                send2trash(str(f))
            else:
                f.unlink()
            deleted += 1
        except Exception as e:
            print("Gagal menghapus", f, ":", e)
            failed += 1

    print(f"Selesai. Dihapus: {deleted}. Gagal: {failed}.")


if __name__ == "__main__":
    main()
