import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# ---------------- Prepare Output File ----------------

OUTPUT_FILE = "STATISTICS.TXT"
OUTPUT_FOLDER = "stats"

os.makedirs(OUTPUT_FOLDER, exist_ok=True)
f = open(f"{OUTPUT_FOLDER}/{OUTPUT_FILE}", "w", encoding="utf-8")


def log(text):
    print(text)
    f.write(text + "\n")

# ---------------- Load & Clean ----------------
df = pd.read_csv("ALL_STATS_COMBINED.CSV", sep=';')
df.columns = [c.strip() for c in df.columns]

# Ensure Programmes is string
df['Programmes'] = df['Programmes'].astype(str)

# ---------------- Expand Programmes ----------------
df_exp = df.assign(
    Programmes=df['Programmes'].str.split('|')
).explode('Programmes')

df_exp['Programmes'] = df_exp['Programmes'].str.strip()

# ---------------- APPLY MSc RULE ----------------
# If a person has ≥1 MSc programme → remove all their BSc entries.
df_exp['ID'] = df_exp['Last Name'] + "|" + df_exp['First Name']
students_with_msc = set(
    df_exp[df_exp['Programmes'].str.contains("MSc", case=False, na=False)]['ID']
)

df_filtered = df_exp[
    ~((df_exp['ID'].isin(students_with_msc)) & 
      (df_exp['Programmes'].str.contains("BSc", case=False, na=False)))
]

# ---------------- Top 10 Programmes ----------------
programme_counts = df_filtered['Programmes'].value_counts()
top10_programmes = programme_counts.head(10).index.tolist()
df_top10 = df_filtered[df_filtered['Programmes'].isin(top10_programmes)]


# ---------------- Basic Overview ----------------
log("STATISTICS\n------")
log(f"Total number of students: {len(df)}")
log(f"Total number of columns: {df.shape[1]}")



log("\n------")
dutch_counts = df['Dutch-Speaking'].value_counts()
log(str(dutch_counts))

log("\n------")
study_counts = df['Study Level'].value_counts()
log(str(study_counts))

# Programme
log("\n------")
log(str(programme_counts))





# ---------------- Visualizations ----------------


# study Level bar chart
plt.figure(figsize=(10,5))
sns.countplot(
    data=df,
    y='Study Level',
    order=df['Study Level'].value_counts().index
)
plt.title("Study Level Distribution")
plt.savefig(f"{OUTPUT_FOLDER}/study_level_distribution.png")
plt.show()






# top 10 programmes

sns.set(style="whitegrid")

plt.figure(figsize=(12,6))
sns.countplot(
    data=df_top10,
    y='Programmes',
    order=top10_programmes,
    palette='tab10',
    legend=False,
)
plt.title("Programme Distribution (Top 10)")
plt.ylabel("")
plt.tight_layout()
plt.savefig(f"{OUTPUT_FOLDER}/programme_distribution_top10.png")
plt.show()

sns.set(style="whitegrid")



# ---------------- Visualizations DUTCH SPEAKING ----------------

log("\n------")
cross_tab = pd.crosstab(df['Study Level'], df['Dutch-Speaking'])
log(str(cross_tab))





# Stacked bar chart: Dutch-Speaking by Study Level
cross_tab.plot(kind='bar', stacked=True, figsize=(10,7))
plt.title("Dutch-Speaking by Study Level")
plt.ylabel("Count")
plt.savefig(f"{OUTPUT_FOLDER}/dutch-speaking_by_study_level.png")
plt.show()



f.close()
