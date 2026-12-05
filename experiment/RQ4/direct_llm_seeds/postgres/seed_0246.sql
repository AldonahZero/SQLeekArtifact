CREATE TYPE comp11 AS (a int, b text); SELECT textout((SELECT ROW(1, 'nested')::comp11)::text);
