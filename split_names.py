import csv
import sys
import os
import unicodedata

def strip_accents(s):
    """Return an ASCII-normalized version of the string."""
    if not s:
        return s
    nfkd = unicodedata.normalize('NFKD', s)
    return ''.join(c for c in nfkd if not unicodedata.combining(c))

def get_group(normalized_last_name):
    """Group based on normalized last-name first letter."""
    if not normalized_last_name:
        return "T-Z"
    first_letter = normalized_last_name[0].upper()

    if 'A' <= first_letter <= 'G':
        return "A-G"
    elif 'H' <= first_letter <= 'L':
        return "H-L"
    elif 'M' <= first_letter <= 'S':
        return "M-S"
    else:
        return "T-Z"

def split_csv_by_lastname(input_file):
    groups = { "A-G": [], "H-L": [], "M-S": [], "T-Z": [] }

    with open(input_file, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)

        for row in reader:
            first_name = row[0]
            last_name = row[1]

            # Normalize both
            normalized_first = strip_accents(first_name.strip())
            normalized_last  = strip_accents(last_name.strip())

            # Determine group based on normalized last name
            group = get_group(normalized_last)

            # Write normalized names to output
            new_row = [normalized_first, normalized_last]

            groups[group].append(new_row)

    base, ext = os.path.splitext(input_file)

    for group, rows in groups.items():
        output_file = f"{base}_{group}{ext}"
        with open(output_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)
        print(f"Created: {output_file}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python split_names.py <inputfile.csv>")
    else:
        split_csv_by_lastname(sys.argv[1])
