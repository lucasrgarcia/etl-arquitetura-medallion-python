# ETL em Arquitetura Medallion com Python

Pipeline de dados em Python seguindo a arquitetura medallion (bronze / silver / gold): ingestão de uma API pública, normalização dos dados e carga em um banco PostgreSQL rodando em Docker.

## Stack

- Python (pandas, requests, psycopg2, SQLAlchemy)
- PostgreSQL via Docker Compose
- Jupyter Notebook (matplotlib) para visualização

## Arquitetura

```
src/                    código do pipeline
01-bronze-raw/          dados brutos, como vieram da origem (CSV/JSON)
02-silver-validated/    dados normalizados e deduplicados (Parquet)
03-gold-enriched/       dados combinados via JOIN e prontos para análise
```

- **Bronze**: `src/get_data.py` lê os CEPs de `users.csv` e consulta a [ViaCEP](https://viacep.com.br/) para gerar `cep_info.csv`.
- **Silver**: `src/normalize_data.py` lê tudo que está em `01-bronze-raw/`, normaliza (remove duplicatas, trata colunas com listas) e salva como `.parquet`.
- **Gold**: `src/load_to_db.py` carrega os arquivos da silver no Postgres. `03-gold-enriched/query.sql` faz o JOIN entre `users` e `cep_info`, consumido pelo notebook `data-view.ipynb` para visualização.

## Banco de dados

Postgres sobe via Docker Compose:

```bash
docker compose up -d
```

Credenciais padrão (ver `docker-compose.yml`): usuário `postgres`, senha `postgres`, banco `postgres`, porta `5433` (ajustada para não colidir com uma instalação local de Postgres na porta 5432).

`src/conection.py` tem a classe `DB`, com os métodos `create_table`, `insert_data`, `select_all_data_from_table` e `close`.

## Como rodar

```bash
pip install -r requirements.txt
docker compose up -d
python src/get_data.py
python src/normalize_data.py
python src/load_to_db.py
```

Depois, abra `03-gold-enriched/data-view.ipynb` para ver a tabela combinada e o gráfico de distribuição por ano de nascimento.
