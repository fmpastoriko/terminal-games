create table post as select distinct post_id, title from (select post_id, title, unnest(string_split(tags, ',')) as tag from posts_raw);
create table tag as select row_number() over (order by tag_name) as tag_id, tag_name from (select distinct trim(unnest(string_split(tags, ','))) as tag_name from posts_raw);
create table post_tag as select distinct p.post_id, t.tag_id from (select post_id, trim(unnest(string_split(tags, ','))) as tag_name from posts_raw) p join tag t using (tag_name);
