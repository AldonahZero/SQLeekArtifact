CREATE TYPE nested_comp AS (id int, label text, tags text[]); SELECT textout(ROW(42, 'tagged', ARRAY['a','b'])::nested_comp::text);
