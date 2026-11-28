import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()

engine = create_engine(os.getenv('DATABASE_URL'))

result_df = pd.read_sql('select m.title as movie_title, s.title as segment_title, c.name as name from movie m, segments s, characters c, segment_characters sc where m.id = s.movie_id and s.id = sc.segment_id and c.id = sc.character_id', con=engine)

result_df.to_csv('report_query.csv', index=False, encoding='utf-8-sig')

