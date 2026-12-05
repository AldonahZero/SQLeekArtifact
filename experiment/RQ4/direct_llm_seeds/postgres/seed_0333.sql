CREATE TYPE nested AS (id int, info text); SELECT textout(ROW(42, 'deep')::nested::text);
