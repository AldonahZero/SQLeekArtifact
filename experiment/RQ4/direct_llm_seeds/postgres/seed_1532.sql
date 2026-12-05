CREATE TYPE nested AS (id int, p pair); SELECT textout(ROW(2, ROW(3, 'inner')::pair)::nested::text);
