import os
from pathlib import Path
import pandas as pd
import re

# Foldery wejściowy i wyjściowy
sql_dir = Path("dataSQL")     # <- tu są wszystkie pliki logdatabase_test[].sql
csv_root_dir = Path("dataCSV")  # <- tu powstaną podfoldery data_[], a wnich zapisane będą pliki .csv
csv_root_dir.mkdir(exist_ok=True)

# Tabele, które chcemy wyciągnąć (do klasyfikacji)
target_tables = {
    "stockApp_trafficlog",
    "stockApp_marketlog",
    "stockApp_tradelog"
}

# Funkcja do parsowania jednej sekcji COPY
def parse_copy_section(copy_header, lines):
    match = re.search(r'COPY public."(\w+)" \((.*?)\) FROM stdin;', copy_header)
    if not match:
        return None, None, None
    table_name = match.group(1)
    columns = [col.strip().strip('"') for col in match.group(2).split(",")]
    data = [line.strip().split("\t") for line in lines if line.strip() and line.strip() != "\\."]
    return table_name, columns, data

# Przejście przez wszystkie pliki SQL
for i in range(1, 30):
    sql_file = sql_dir / f"logdatabase_test{i}.sql"
    if not sql_file.exists():
        print(f"Plik {sql_file.name} nie istnieje, pomijam.")
        continue

    # Podkatalog dla danych z danego testu
    test_csv_dir = csv_root_dir / f"data_{i}"
    test_csv_dir.mkdir(exist_ok=True)

    with open(sql_file, "r", encoding="utf-8") as f:
        lines = f.readlines()

    j = 0
    while j < len(lines):
        line = lines[j]
        if line.startswith("COPY public"):
            copy_header = line.strip()
            data_block = []
            j += 1
            while j < len(lines) and lines[j].strip() != "\\.":
                data_block.append(lines[j])
                j += 1
            j += 1  # pomin linię z "\."

            table_name, columns, data = parse_copy_section(copy_header, data_block)

            if table_name in target_tables:
                df = pd.DataFrame(data, columns=columns)
                output_file = test_csv_dir / f"{table_name}.csv"
                df.to_csv(output_file, index=False)
                print(f"Zapisano: {output_file}")
        else:
            j += 1

print("\n\nParsowanie zakończone.")
