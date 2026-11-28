from sqlalchemy import create_engine
from sqlalchemy import text
import os
from dotenv import load_dotenv

load_dotenv()

engine = create_engine(os.getenv('DATABASE_URL'))

create_movies_table = """
 create table if not exists movie (
 id serial primary key,
 title varchar(255) not null,
 year integer not null);
 
 create table if not exists segments (
 id serial primary key,
 movie_id integer references movie(id) on delete cascade,
 title varchar(255) not null,
 episode_number integer not null,
 description text
 );
 
 create table if not exists characters (
 id serial primary key,
 name varchar(255) not null
 );
 
 create table if not exists segment_characters (
 segment_id integer references segments(id) on delete cascade,
 character_id integer references characters(id) on delete cascade,
 primary key(segment_id, character_id)
 );
 """

with engine.connect() as connection:
    connection.execute(text(create_movies_table))
    connection.commit()