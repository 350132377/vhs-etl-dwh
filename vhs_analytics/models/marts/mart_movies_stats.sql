select m.title, m.year, count(distinct s.id) as segment_count, count(distinct sc.character_id) as character_count
from public.movie m 
left join public.segments s on m.id = s.movie_id
left join public.segment_characters sc on s.id = sc.segment_id
group by m.title, m.year
