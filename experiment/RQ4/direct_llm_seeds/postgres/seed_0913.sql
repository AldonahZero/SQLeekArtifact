CREATE TYPE nested AS (id int, label text, tags text[]); SELECT textout(ROW(7, 'seven', ARRAY['a','b'])::nested::text);
