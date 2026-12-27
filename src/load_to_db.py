import os
import pandas as pd
from conection import DB

silver_dir = "02-silver-validated"

db = DB(host="localhost", port=5433, database="postgres", user="postgres", password="postgres")

for file in os.listdir(silver_dir):
    table_name = os.path.splitext(file)[0]
    df = pd.read_parquet(os.path.join(silver_dir, file))

    db.create_table(table_name, df.columns.tolist())
    db.insert_data(table_name, df)

db.close()
