CREATE TYPE nested AS (id int, p pair); SELECT textout(textin(ROW(1, ROW('a','b')::pair)::nested::text));
