import os
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import argparse

all_slots = ["14:00-14:15", "14:15-14:30", "14:30-14:45", "14:45-15:00", "15:00-15:15", "15:15-15:30", "15:30-15:45", "15:45-16:00", "16:00-16:15", "16:15-16:30"]

def preprocess_txt_file(txt_path):
    try:
        with open(txt_path, 'r', encoding='utf-8') as file:
            lines = file.readlines()
    except UnicodeDecodeError:
        with open(txt_path, 'r', encoding='latin-1') as file:
            lines = file.readlines()

    processed_lines = []
    for line in lines:
        columns = [col.strip() for col in line.strip().split(",")]
        
        if len(columns) > 3:
            program_name = ", ".join(columns[3:])
            columns = columns[:3] 
            columns.append(f'"{program_name}"')  
            line = ",".join(columns)

        processed_lines.append(line + "\n")

    with open(txt_path, 'w', encoding='utf-8') as file:
        file.writelines(processed_lines)

def process_txt_file(txt_path, company_name, f):
    preprocess_txt_file(txt_path)
   
    f.write(f"{company_name}, ")
   
    df = pd.read_csv(txt_path, delimiter=",", header=0, quotechar='"')
    
    df.columns = ["Last Name", "First Name", "Slot", "Programmes"]
    df = df[["Slot"]]

    compmany_slot_set = set()

    for _, row in df.iterrows():
        compmany_slot_set.add(row["Slot"])   

    for slot in all_slots:
        if slot in compmany_slot_set:
            f.write("X, ")
        else:
            f.write(", ")

    f.write("\n")

    

def process_files_in_folder(input_folder, output_file):

    with open(output_file, 'w+') as f:
        f.write("Company, ")
        for slot in all_slots:
            f.write(f"{slot}, ")
        f.write("\n")
        for filename in os.listdir(input_folder):
            if filename.endswith(".txt"):
                company_name = os.path.splitext(filename)[0]

                if company_name:
                    txt_path = os.path.join(input_folder, filename)
                    print(company_name)
                    process_txt_file(txt_path, company_name, f)
def main():
    parser = argparse.ArgumentParser(description="Process all TXT files in a folder and generate an Excel with the slots as columns and the taken slots for each company as a row.")
    parser.add_argument("input_folder", help="Path to the folder containing .txt files")
    parser.add_argument("output_file", help="Path to the output .csv file")
    args = parser.parse_args()
    process_files_in_folder(args.input_folder, args.output_file)

if __name__ == "__main__":
    main()
