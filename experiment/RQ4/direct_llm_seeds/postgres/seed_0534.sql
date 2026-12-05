CREATE TYPE nested AS (id int, info text); SELECT textout(textin(ROW(42, 'nested value')::nested::text));
