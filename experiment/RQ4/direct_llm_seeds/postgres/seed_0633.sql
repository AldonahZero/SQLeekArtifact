CREATE TYPE nested AS (id int, info text); SELECT textout(ROW(7, 'nested value')::nested::text);
