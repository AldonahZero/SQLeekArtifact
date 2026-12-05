CREATE TYPE nested AS (id int, p pair); SELECT textout(ROW(1, ROW(2, 'two')::pair)::nested::text);
