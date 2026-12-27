import os
import pandas as pd


class NormalizeData:
    def __init__(self, input_dir, output_dir):
        self.input_dir = input_dir
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def normalize_data(self):
        for file in os.listdir(self.input_dir):
            df = self._load_dataframe(file)
            if df is None:
                print(f"Arquivo {file} ignorado (formato não suportado)")
                continue

            output_path = self._clean_and_save(df, file)
            print(f"Arquivo {file} normalizado e salvo como {output_path}")

    def _load_dataframe(self, file):
        input_path = os.path.join(self.input_dir, file)
        ext = os.path.splitext(file)[1].lower()

        if ext == '.csv':
            return pd.read_csv(input_path)

        if ext == '.json':
            try:
                # a maioria dos nossos JSONs vem como uma lista de objetos
                return pd.read_json(input_path)
            except ValueError:
                # mas alguns vêm em formato NDJSON (um objeto por linha), daí cai aqui
                return pd.read_json(input_path, lines=True)

        return None

    def _clean_and_save(self, df, file):
        name = os.path.splitext(file)[0]
        output_path = os.path.join(self.output_dir, f'{name}.parquet')

        # listas não são "hashable", então o drop_duplicates quebra se alguma coluna tiver listas
        # (ex.: a coluna "tags" do products.json) — convertendo pra string isso é resolvido
        list_columns = [col for col in df.columns if df[col].apply(lambda x: isinstance(x, list)).any()]
        for col in list_columns:
            df[col] = df[col].apply(lambda x: str(x) if isinstance(x, list) else x)

        df = df.drop_duplicates().reset_index(drop=True)
        df.to_parquet(output_path, index=False)
        return output_path


if __name__ == "__main__":
    normalize_data = NormalizeData(input_dir='01-bronze-raw', output_dir='02-silver-validated')
    normalize_data.normalize_data()
