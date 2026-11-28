import pandas as pd
import json
from sqlalchemy import create_engine, text
import logging as lg
import os
from dotenv import load_dotenv

load_dotenv()

lg.basicConfig(filename='etl.log', level=lg.INFO, format='%(asctime)s - %(levelname)s - %(message)s', encoding='utf-8')

engine = create_engine(os.getenv('DATABASE_URL'))

lg.info("чтение json файла")
with open('source_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)
    
df = pd.json_normalize(data, record_path='segments', meta=['title', 'year'])

df = df[df['year'] >= int('2012')]
pd.set_option('display.max_columns', None)

movies_table = df[['title', 'year']].drop_duplicates()

with engine.begin() as connection:
    connection.execute(text('truncate table movie, characters restart identity cascade;'))

lg.info("загрузка данных в таблицу movie")
try:
    movies_table.to_sql(name='movie', con=engine,  if_exists='append', index=False)
except Exception as e:
    lg.error(f"ошибка загрузки данных в таблицу movie {e}")

db_movies = pd.read_sql('select * from movie', con=engine)

segment_table = pd.merge(df, db_movies, on='title')

segments_to_load = (
    segment_table[['id', 'segment_title', 'episode_number', 'description']]
    .rename(columns={'id' : 'movie_id', 'segment_title' : 'title'})
)

lg.info("загрузка данных в таблицу segments")
try:
    segments_to_load.to_sql(name='segments', con=engine, if_exists='append', index=False)
except Exception as e:
    lg.error(f"ошибка загрузки данных в таблицу segments {e}")

characters_table = (
    df[['characters']]
    .explode('characters')
    .dropna()
    .drop_duplicates()
    .rename(columns={'characters' : 'name'})
)

lg.info("загрузка данных в таблицу characters")
try:
    characters_table.to_sql(name='characters', con=engine, if_exists='append', index=False)
except Exception as e:
    lg.error(f"ошибка загрузки данных в таблицу characters {e}")

db_segments = pd.read_sql('select * from segments', con=engine)
db_characters = pd.read_sql('select * from characters', con=engine)

pairs_df = (
    df[['segment_title', 'characters']]
    .explode('characters')
    .dropna()
    .rename(columns={'segment_title' : 'title', 'characters' : 'name'})
)

merged_segments = (
    pd.merge(pairs_df, db_segments, on='title')
    .rename(columns={'id' : 'segment_id'})
)

merged_all = (
    pd.merge(merged_segments, db_characters, on='name')
    .rename(columns={'id' : 'character_id'})
    [['segment_id', 'character_id']]
    .dropna()
    .drop_duplicates()
)

lg.info("загрузка данных в таблицу segment_characters")
try:
    merged_all.to_sql(name='segment_characters', con=engine, if_exists='append', index=False)
except Exception as e:
    lg.error(f"ошибка загрузки данных в таблицу segment_characters {e}")

lg.info("скрипт выполнен")