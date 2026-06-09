import os
import pandas as pd
import argparse

participants = set()

map = dict()

INNER_DELIM = "||"

def process_file(input_file):
    try:
        with open(input_file, 'r', encoding='utf-8') as file:
            lines = file.readlines()
    except UnicodeDecodeError:
        with open(input_file, 'r', encoding='latin-1') as file:
            lines = file.readlines()

    for line in lines[1:]:
        columns = [col.strip() for col in line.strip().split(",")]
        
        last_name = columns[1]
        first_name = columns[0]

        participants.add((last_name, first_name))

def process_file_alternative(input_file):
    try:
        with open(input_file, 'r', encoding='utf-8') as file:
            lines = file.readlines()
    except UnicodeDecodeError:
        with open(input_file, 'r', encoding='latin-1') as file:
            lines = file.readlines()

    header = lines[0]
    header_columns = [col.strip() for col in header.strip().split(",")]
    slot_idx = None
    for i in range(len(header_columns)):
        item = header_columns[i]
        if item.lower() == "slot":
            slot_idx = i
            break

    for line in lines[1:]:
        columns = [col.strip() for col in line.strip().split(",")]
        
        if slot_idx is not None:
            del columns[slot_idx]

        last_name = columns[1]
        first_name = columns[0]


        key = (first_name, last_name)
        
        details = columns[2:]

        # print(details)

        participants.add(key)
        map[(first_name, last_name)] = details


def process_files_in_folder(input_folder, output_file, as_is = False, unknown_file = None):

    for filename in os.listdir(input_folder):
        if filename.endswith(".txt"):
            txt_path = os.path.join(input_folder, filename)
            if as_is:
                process_file_alternative(txt_path)
            else:
                process_file(txt_path)


    p = list(participants)
    p.sort(key=lambda x:x[1].lower())

    unknowns = []

    if as_is:
        with open(output_file, 'w+', encoding='utf-8') as f:
            f.write("Last Name;First Name;Programmes;Study Level;Dutch-Speaking\n")
            for last_name, first_name in p:
                details = map.get((last_name, first_name))
                details_str = ""
                for item in details:
                    details_str += item + ";"

                details_str = details_str[:-1]

                line = f"{last_name};{first_name};{details_str}\n"

                if unknown_file is not None and "Unknown" in details_str:
                    unknowns.append(line)
                else:
                    f.write(line)

        if unknown_file is not None:
            with open(unknown_file, 'w+', encoding='utf-8') as f:
                f.write("Last Name;First Name;Programmes;Study Level;Dutch-Speaking\n")
                for unknown in unknowns:
                    f.write(unknown)
    else:
        with open(output_file, 'w+', encoding='utf-8') as f:
            for last_name, first_name in p:
                f.write(f"{last_name},{first_name}\n")

        
        

def main():
    parser = argparse.ArgumentParser(description="Process all TXT files in a folder and generate a single text file with all unique participants ")
    parser.add_argument("--as-is", action="store_true", help="Use all columns as they are")
    parser.add_argument("input_folder", help="Path to the folder containing .txt files")
    parser.add_argument("output_file", help="Path to the output .csv file")
    parser.add_argument("unknown_file", nargs='?', default=None, help="Path to output containing only unknowns")
    args = parser.parse_args()
    process_files_in_folder(args.input_folder, args.output_file, args.as_is, args.unknown_file)

if __name__ == "__main__":
    main()
