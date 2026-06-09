import os
import re
import argparse

def rename_files_in_folder(folder_path):
    for filename in os.listdir(folder_path):
        if not os.path.isfile(os.path.join(folder_path, filename)):
            continue

        if "with" not in filename:
            continue

        try:
            name_part = filename.split("with", 1)[-1]

            name_part, ext = os.path.splitext(name_part)

            cleaned_name = re.sub(r'[\s_]*\d+$', '', name_part).strip()

            new_filename = f"{cleaned_name}{ext}"

            old_path = os.path.join(folder_path, filename)
            new_path = os.path.join(folder_path, new_filename)

            os.rename(old_path, new_path)
            print(f"Renamed: {filename} -> {new_filename}")
        except Exception as e:
            print(f"Error processing {filename}: {e}")

def main():
    parser = argparse.ArgumentParser(description="Rename files in a folder based on 'with' keyword and cleanup.")
    parser.add_argument("folder", help="Path to the folder containing files to rename")

    args = parser.parse_args()
    rename_files_in_folder(args.folder)

if __name__ == "__main__":
    main()
