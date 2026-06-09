import pandas as pd
import argparse
import os
import math

INNER_DELIM = " | "

def process_programmes(programme_row: str):
    return programme_row.replace(";", INNER_DELIM).replace(",", INNER_DELIM)

def extract_columns_to_txt(xls_path, txt_path, non_slotted=False, languages = False, study = False, faculty = False):
    # if non-slotted mode is enabled, header is first row
    header_row_index = 0 if non_slotted else 1

    df = pd.read_excel(xls_path, header=header_row_index)

    required_columns = ["Last Name", "First Name", "Programmes "]
    if not non_slotted:
        required_columns += ["Start of the slot", "End of the slot"]

    for col in required_columns:
        if col not in df.columns:
            print(xls_path)
            print(txt_path)
            raise ValueError(f"Missing column: {col}")

    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write("Last Name,First Name,Slot,Programmes")
        # if faculty is True:
        #     f.write(",Programmes")

        if study is True:
            f.write(",Study Level")            

        if languages is True:
            f.write(",Dutch-speaking")

        f.write("\n")
        for _, row in df.iterrows():
            if "Title" in df.columns and pd.isna(row["Title"]):
                continue

            values = []

            if non_slotted:
                slot = "N/A"
            else:
                start_time = str(row["Start of the slot"]).split(" ")[1]
                end_time = str(row["End of the slot"]).split(" ")[1]
                slot = f"{start_time}-{end_time}"

            values.append(str(row["Last Name"]))
            values.append(str(row["First Name"]))
            values.append(slot)

            programmes = row["Programmes "]

            if pd.isna(programmes):
                if faculty is True:
                    values.append("Unknown")
                if study is True:
                    values.append("Unknown")
            else:
                if faculty is True:
                    processed_programmes = process_programmes(str(programmes))
                    values.append(processed_programmes)
                if study is True:
                    if "PhD" in str(programmes):
                        values.append("PhD")
                    elif "PDEng" in str(programmes):
                        values.append("PDEng")
                    elif "MSc" in str(programmes):
                        values.append("MSc")
                    elif "BSc" in str(programmes):
                        values.append("BSc")

            if pd.isna(row["Languages"]):
                if languages is True:
                    values.append("No")
            else:
                if languages is True:
                    if "Dutch" in str(row["Languages"]):
                        values.append("Yes")
                    else:
                        values.append("No")


            f.write(", ".join(values) + "\n")

    print(f"Data written to {txt_path}")


def process_files_in_folder(input_folder, output_folder, non_slotted=False, languages = False, study = False, faculty = False):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for filename in os.listdir(input_folder):
        if filename.endswith(".xls"):
            xls_path = os.path.join(input_folder, filename)
            txt_filename = os.path.splitext(filename)[0] + ".txt"
            txt_path = os.path.join(output_folder, txt_filename)
            extract_columns_to_txt(xls_path, txt_path, non_slotted, languages, study, faculty)


def main():
    parser = argparse.ArgumentParser(
        description="Process all Excel files in a folder and extract specific columns to TXT."
    )
    parser.add_argument("input_folder", help="Path to the folder containing .xls files")
    parser.add_argument("output_folder", help="Path to the folder where output .txt files will be saved")
    parser.add_argument("--non-slotted", action="store_true", help="If enabled, ignores time slots and uses header row index 0")
    parser.add_argument("--languages", action="store_true", help="Stores languages")
    parser.add_argument("--study", action="store_true", help="Stores study level (BSc, MSc etc.)")
    parser.add_argument("--faculty", action="store_true", help="Stores faculty")


    args = parser.parse_args()

    process_files_in_folder(args.input_folder, args.output_folder, args.non_slotted, args.languages, args.study, args.faculty)


if __name__ == "__main__":
    main()
