"""
file_organizer.py

A professional, beginner-friendly file organizer script that sorts files into
category folders based on their extensions.

Features:
- Accepts optional user directory input (defaults to system Downloads folder)
- Creates category folders if missing
- Moves files safely without overwriting (auto-renames duplicates)
- Ignores directories and hidden/system files
- Provides a clear summary report
- Uses only Python standard library
- Cross-platform compatible (Windows/Linux/macOS)
"""

import os
import shutil
from pathlib import Path
from typing import Dict, Tuple


# ----------------------------- CONFIGURATION ----------------------------- #

EXTENSION_MAP: Dict[str, Tuple[str, ...]] = {
    "Images": (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg"),
    "Documents": (".pdf", ".doc", ".docx", ".txt", ".xls", ".xlsx", ".ppt", ".pptx", ".csv"),
    "Videos": (".mp4", ".mkv", ".avi", ".mov", ".wmv"),
    "Audio": (".mp3", ".wav", ".aac", ".flac", ".ogg"),
    "Archives": (".zip", ".rar", ".7z", ".tar", ".gz"),
    "Code": (".py", ".js", ".html", ".css", ".cpp", ".c", ".java", ".json", ".xml"),
}

CATEGORY_FOLDERS = list(EXTENSION_MAP.keys()) + ["Others"]


# ----------------------------- HELPER FUNCTIONS ----------------------------- #

def get_default_downloads() -> Path:
    """
    Returns the user's default Downloads directory in a cross-platform way.
    Falls back to the home directory if Downloads does not exist.
    """
    downloads = Path.home() / "Downloads"
    return downloads if downloads.exists() else Path.home()


def get_target_directory() -> Path:
    """
    Prompts the user for a directory path.
    If empty, returns the system Downloads folder.
    Validates existence before returning.
    """
    user_input = input("Enter directory path to organize (Press Enter for Downloads): ").strip()

    if not user_input:
        target = get_default_downloads()
        print(f"Using default Downloads folder: {target}")
    else:
        target = Path(user_input).expanduser()

    if not target.exists() or not target.is_dir():
        raise FileNotFoundError("Invalid directory path provided.")

    return target


def create_category_folders(base_dir: Path) -> Dict[str, Path]:
    """
    Creates category folders inside the base directory if they do not exist.

    Returns:
        Dictionary mapping category names to their folder paths.
    """
    folders = {}
    for category in CATEGORY_FOLDERS:
        folder_path = base_dir / category
        folder_path.mkdir(exist_ok=True)
        folders[category] = folder_path
    return folders


def is_hidden(file_path: Path) -> bool:
    """
    Determines if a file is hidden (cross-platform safe).
    """
    return file_path.name.startswith(".")


def categorize_file(file_path: Path) -> str:
    """
    Determines the category of a file based on its extension.
    """
    extension = file_path.suffix.lower()
    for category, extensions in EXTENSION_MAP.items():
        if extension in extensions:
            return category
    return "Others"


def get_safe_destination(dest_folder: Path, file_name: str) -> Path:
    """
    Prevents overwriting by renaming files if duplicates exist.
    Example: file.txt -> file (1).txt
    """
    destination = dest_folder / file_name

    if not destination.exists():
        return destination

    stem = destination.stem
    suffix = destination.suffix
    counter = 1

    while True:
        new_name = f"{stem} ({counter}){suffix}"
        new_destination = dest_folder / new_name
        if not new_destination.exists():
            return new_destination
        counter += 1


# ----------------------------- CORE LOGIC ----------------------------- #

def organize_files(base_dir: Path) -> None:
    """
    Organizes files in the base directory into categorized folders.

    Provides a detailed summary at the end.
    """
    folders = create_category_folders(base_dir)

    total_files = 0
    skipped_files = 0
    error_count = 0
    moved_count = {category: 0 for category in CATEGORY_FOLDERS}

    for item in base_dir.iterdir():
        try:
            # Skip directories and hidden files
            if item.is_dir() or is_hidden(item):
                continue

            total_files += 1

            category = categorize_file(item)
            destination_folder = folders[category]

            safe_destination = get_safe_destination(destination_folder, item.name)

            shutil.move(str(item), str(safe_destination))
            moved_count[category] += 1

        except Exception as e:
            error_count += 1
            skipped_files += 1
            print(f"Error processing {item.name}: {e}")

    # ----------------------------- SUMMARY ----------------------------- #
    print("\n" + "=" * 50)
    print("FILE ORGANIZATION SUMMARY")
    print("=" * 50)
    print(f"Total files scanned : {total_files}")

    print("\nFiles moved per category:")
    for category, count in moved_count.items():
        print(f"  {category:<10} : {count}")

    print(f"\nFiles skipped      : {skipped_files}")
    print(f"Errors encountered : {error_count}")
    print("=" * 50)


# ----------------------------- ENTRY POINT ----------------------------- #

def main():
    """
    Entry point of the script.
    """
    try:
        target_directory = get_target_directory()
        organize_files(target_directory)
    except Exception as e:
        print(f"Fatal error: {e}")


if __name__ == "__main__":
    main()