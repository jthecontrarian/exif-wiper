#!/usr/bin/env python3

import os
import argparse
from datetime import datetime
from PIL import Image
import piexif


def build_exif(now_str):
    """Return minimal EXIF with only timestamps."""
    return {
        "0th": {
            piexif.ImageIFD.DateTime: now_str,
        },
        "Exif": {
            piexif.ExifIFD.DateTimeOriginal: now_str,
            piexif.ExifIFD.DateTimeDigitized: now_str,
        },
        "GPS": {},
        "1st": {},
        "thumbnail": None,
    }


def process_images(directory, recursive=False, dry_run=False, keep_dates=False):
    now_str = datetime.now().strftime("%Y:%m:%d %H:%M:%S")

    walker = os.walk(directory) if recursive else [
        (directory, [], os.listdir(directory))
    ]

    for root, _, files in walker:
        for file in files:
            if not file.lower().endswith((".jpg", ".jpeg")):
                continue

            path = os.path.join(root, file)

            try:
                img = Image.open(path)

                if keep_dates:
                    exif_bytes = piexif.dump(build_exif(now_str))
                    action = "CLEANED (dates kept)"
                else:
                    exif_bytes = b""
                    action = "WIPED"

                if dry_run:
                    print(f"[DRY RUN] Would {action}: {path}")
                    continue

                img.save(path, exif=exif_bytes)
                print(f"{action}: {path}")

            except Exception as e:
                print(f"Failed: {path} -> {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Wipe EXIF metadata from JPG/JPEG images (default: remove everything)."
    )

    parser.add_argument("directory", help="Target directory")

    parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Process subdirectories"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview only"
    )

    parser.add_argument(
        "--keep-dates",
        action="store_true",
        help="Keep timestamps (DateTime fields only)"
    )

    args = parser.parse_args()

    if not os.path.isdir(args.directory):
        print(f"Error: '{args.directory}' is not a valid directory")
        return

    process_images(
        args.directory,
        recursive=args.recursive,
        dry_run=args.dry_run,
        keep_dates=args.keep_dates
    )


if __name__ == "__main__":
    main()