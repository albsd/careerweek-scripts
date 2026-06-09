import pandas as pd
import argparse

def xlsx_to_contact_csv(input_file: str, output_file: str):
    # Read XLSX
    df = pd.read_excel(input_file)

    # Columns that contain contact names
    contact_cols = [
        "Contact 1 Name",
        "Contact 2 Name",
        "Contact 3 Name",
        "Contact 4 Name",
        "Contact 5 Name"
    ]

    rows = []

    for _, row in df.iterrows():
        company = row["Company"]

        for col in contact_cols:
            name = str(row.get(col, "")).strip()

            # Skip blanks or N/A-like values
            if name and name.lower() != "n/a" and name.lower() != "nan":
                rows.append({"Company": company, "Name": name})

    # Save CSV
    out_df = pd.DataFrame(rows)
    out_df.to_csv(output_file, index=False)

def main():
    parser = argparse.ArgumentParser(description="Convert XLSX contact sheet to CSV")
    parser.add_argument("--input", "-i", required=True, help="Input XLSX file")
    parser.add_argument("--output", "-o", required=True, help="Output CSV file")
    args = parser.parse_args()

    xlsx_to_contact_csv(args.input, args.output)

if __name__ == "__main__":
    main()
