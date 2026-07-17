#!/usr/bin/env python3

import os
import argparse
from datetime import datetime
from PIL import Image
import piexif


def update_exif_date(directory, recursive=False, dry_run=False):
    now_str = datetime.now().strftime("%Y:%m:%d %H:%M:%S")

    if recursive:
        walker = os.walk(directory)
    else:
        # Only current directory
        walker = [(directory, [], os.listdir(directory))]

    for root, _, files in walker:
        for file in files:
            if file.lower().endswith((".jpg", ".jpeg")):
                path = os.path.join(root, file)

                try:
                    img = Image.open(path)

                    # Load existing EXIF data or create new
                    if "exif" in img.info:
                        exif_dict = piexif.load(img.info["exif"])
                    else:
                        exif_dict = {
                            "0th": {},
                            "Exif": {},
                            "1st": {},
                            "thumbnail": None,
                        }

                    # Update EXIF date fields
                    exif_dict["Exif"][piexif.ExifIFD.DateTimeOriginal] = now_str
                    exif_dict["Exif"][piexif.ExifIFD.DateTimeDigitized] = now_str
                    exif_dict["0th"][piexif.ImageIFD.DateTime] = now_str

                    if dry_run:
                        print(f"[DRY RUN] Would update: {path}")
                        continue

                    exif_bytes = piexif.dump(exif_dict)

                    # Save updated EXIF
                    img.save(path, exif=exif_bytes)

                    print(f"Updated: {path}")

                except Exception as e:
                    print(f"Failed: {path} -> {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Update EXIF date of JPG/JPEG images to current time."
    )

    parser.add_argument(
        "directory",
        help="Path to directory containing images"
    )

    parser.add_argument(
        "-r", "--recursive",
        action="store_true",
        help="Process subdirectories recursively"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without modifying files"
    )

    args = parser.parse_args()

    if not os.path.isdir(args.directory):
        print(f"Error: '{args.directory}' is not a valid directory")
        return

    update_exif_date(args.directory, args.recursive, args.dry_run)


if __name__ == "__main__":
    main()