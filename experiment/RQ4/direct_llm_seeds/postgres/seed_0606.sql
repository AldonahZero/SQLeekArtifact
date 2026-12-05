CREATE TYPE nested AS (id int, p pair); SELECT textout(ROW(2, ROW(3, 'three')::pair)::nested::text);
