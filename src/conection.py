import pandas as pd
import psycopg2

class DB:
    
    def __init__(self, host, database, user, password, port=5432):
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.conn = psycopg2.connect(
            host=self.host,
            port=self.port,
            database=self.database,
            user=self.user,
            password=self.password
        )

    def create_table(self, table_name, columns):
        # tudo como TEXT por simplicidade — essa camada ainda não se importa com tipos,
        # só precisa existir a coluna pra receber o dado bruto
        cursor = self.conn.cursor()
        columns_sql = ', '.join([f"{col} TEXT" for col in columns])
        cursor.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({columns_sql})")
        self.conn.commit()
        cursor.close()

    def insert_data(self, table_name, df):
        # usa %s + executemany em vez de montar a query com os valores direto:
        # assim o psycopg2 escapa os dados e evita quebrar com aspas/acentos no meio do texto
        cursor = self.conn.cursor()
        columns = ', '.join(df.columns)
        placeholders = ', '.join(['%s'] * len(df.columns))
        query = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        cursor.executemany(query, df.values.tolist())
        self.conn.commit()
        cursor.close()

    def select_all_data_from_table(self, table_name, limit=10):
        cursor = self.conn.cursor()
        cursor.execute(f"SELECT * FROM {table_name} LIMIT {limit}")
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        cursor.close()
        return pd.DataFrame(rows, columns=columns)

    def close(self):
        self.conn.close()


if __name__ == "__main__":
    # teste rápido do fluxo completo: conecta, cria tabela, insere e lê de volta
    db = DB(host="localhost", port=5433, database="postgres", user="postgres", password="postgres")

    df = pd.DataFrame({"id": [1, 2, 3], "name": ["John", "Jane", "Jim"]})

    db.create_table("test", df.columns.tolist())
    db.insert_data("test", df)

    print(db.select_all_data_from_table("test", 10))

    db.close()