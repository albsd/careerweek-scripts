import os
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import argparse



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

def set_table_font(table, font_name="Aptos", font_size=11):
    for row in table.rows:
        for cell in row.cells:
            for paragraph in cell.paragraphs:
                run = paragraph.runs
                for r in run:
                    r.font.name = font_name
                    r.font.size = Pt(font_size)

                r_element = paragraph._element
                r_fonts = r_element.xpath(".//w:rFonts")[0]
                r_fonts.set(qn("w:eastAsia"), font_name)

def set_column_width(table, size, idx):
    for row in table.rows:
        last_cell = row.cells[idx]
        
        last_cell.width = Inches(size) 

def set_programme_column_font_size(table, font_size=10):
    for row in table.rows[1:]:
        programme_cell = row.cells[3]  
        set_cell_font_size(programme_cell, font_size) 

def set_cell_font_size(cell, font_size):
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.font.size = Pt(font_size) 



def process_txt_file(txt_path, company_name, output_folder):
    preprocess_txt_file(txt_path)
    df = pd.read_csv(txt_path, delimiter=",", header=0, quotechar='"')
    
    df.columns = ["Last Name", "First Name", "Slot", "Programmes"]
    df = df[["Slot", "First Name", "Last Name", "Programmes"]]

    doc = Document()

    heading = doc.add_heading(f"Speed dates: {company_name}", level=1)

    run = heading.runs[0]
    run.font.size = Pt(18)  

    run.font.color.rgb = RGBColor(0, 0, 0)

    doc.add_paragraph("Please indicate if the student showed up to the speed date with a check in the last column.")

    style = doc.styles['Normal']
    font = style.font
    font.name = "Roboto Slab"
    font.size = Pt(12)

    table = doc.add_table(rows=1, cols=len(df.columns) + 1)  
    table.style = 'Table Grid'

    for i, column_name in enumerate(df.columns):
        table.cell(0, i).text = column_name

    table.cell(0, len(df.columns)).text = "✓"  

    for row in df.itertuples(index=False):
        row_cells = table.add_row().cells

        for i, value in enumerate(row):
            row_cells[i].text = str(value)

        row_cells[len(df.columns)].text = ""  

    set_column_width(table, size=0.35, idx=-1) # last column EMPTY
    set_column_width(table, size=1.41, idx=0) # first column SLOT
    set_column_width(table, size=2, idx=1) # first column LAST NAME
    set_column_width(table, size=2, idx=2) # first column FIRST NAME
    set_column_width(table, size=2.6, idx=3) # first column PROGRAMME

    set_table_font(table, font_name="Aptos", font_size=12)
    set_programme_column_font_size(table, font_size=10)

    output_path = os.path.join(output_folder, f"{company_name}.docx")
    doc.save(output_path)

def process_files_in_folder(input_folder, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for filename in os.listdir(input_folder):
        if filename.endswith(".txt"):
            company_name = os.path.splitext(filename)[0]

            if company_name:
                txt_path = os.path.join(input_folder, filename)
                print(company_name)
                process_txt_file(txt_path, company_name, output_folder)

                print(f"Processed {filename} into {company_name}.docx")

def main():
    parser = argparse.ArgumentParser(description="Process all TXT files in a folder and generate DOCX files.")
    parser.add_argument("input_folder", help="Path to the folder containing .txt files")
    parser.add_argument("output_folder", help="Path to the folder where output .docx files will be saved")
    args = parser.parse_args()
    process_files_in_folder(args.input_folder, args.output_folder)

if __name__ == "__main__":
    main()
