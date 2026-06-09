import pandas as pd
import argparse
import csv


def report_line(bad_line):
    print("Bad line: ", bad_line)
    return None 



parser = argparse.ArgumentParser(description="Combine multiple CSV files")
parser.add_argument(
    "sources", 
    nargs='+',  
    help="Paths to input CSV files"
)
parser.add_argument(
    "output", 
    help="Path to output file"
)
args = parser.parse_args()

dfs = [
    pd.read_csv(
        file,
        sep=';',                    
        quoting=csv.QUOTE_MINIMAL,   
        encoding='utf-8-sig',       
        engine='python',
        on_bad_lines=report_line
    )
    for file in args.sources
]

combined_df = pd.concat(dfs, ignore_index=True)

# combined_df = combined_df.drop_duplicates()

combined_df.to_csv(args.output, index=False, sep=';')
