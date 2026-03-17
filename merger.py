import os
from pathlib import Path
import pandas as pd
import re

# Ścieżki
csv_root_dir = Path("dataCSV")
merged_root_dir = Path("dataMerged")
merged_root_dir.mkdir(exist_ok=True)

# Mapa do standaryzacji nazw kolumn
COLUMN_RENAME_MAP = {
    "requestid": "request_id",
    "request_id": "request_id",
    "apitime": "api_time",
    "applicationtime": "application_time",
    "databasetime": "database_time",
    "apimethod": "api_method",
    "endpointurl": "endpoint_url",
    "userclass": "user_class",
    "userid": "user_id",
    "timestampx": "timestamp_x",
    "timestampy": "timestamp_y",
    "idx": "id_x",
    "idy": "id_y"
}

# Normalizacja nazwy kolumny – zamiana camelCase na snake_case, usunięcie spacji, itp.
def normalize_column_names(columns):
    normalized = []
    for col in columns:
        cleaned = re.sub(r"[^a-zA-Z0-9]", "", col).lower()
        mapped = COLUMN_RENAME_MAP.get(cleaned, cleaned)
        normalized.append(mapped)
    return normalized

# Normalizacja całego DataFrame + request_id
def normalize_dataframe(df):
    df.columns = normalize_column_names(df.columns)
    return df

# Przejście po folderach z plikami .csv
for folder in sorted(csv_root_dir.glob("data_*")):
    traffic_file = folder / "stockApp_trafficlog.csv"
    market_file = folder / "stockApp_marketlog.csv"

    try:
        df_traffic = pd.read_csv(traffic_file)
        df_market = pd.read_csv(market_file)

        # Normalizacja wszystkich nazw kolumn
        df_traffic = normalize_dataframe(df_traffic)
        df_market = normalize_dataframe(df_market)

        # Scalanie po request_id
        if "request_id" not in df_traffic.columns or "request_id" not in df_market.columns:
            raise KeyError("Brak kolumny 'request_id' po normalizacji.")

        df_merged = pd.merge(df_traffic, df_market, on="request_id", how="outer")

        # Zapis
        output_file = merged_root_dir / f"{folder.name}.csv"
        df_merged.to_csv(output_file, index=False)
        print(f"✅ Zapisano: {output_file}")

    except Exception as e:
        print(f"❌ Błąd w folderze {folder.name}: {e}")
