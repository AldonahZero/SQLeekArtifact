CREATE TYPE nested AS (id int, name text, tags text[]); SELECT textout(textin(ROW(1, 'test', ARRAY['a','b'])::nested::text));
