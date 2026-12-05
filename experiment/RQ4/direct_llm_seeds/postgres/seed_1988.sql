CREATE TYPE multi AS (a int, b text, c boolean); SELECT (ROW(1, 'test', false)::multi)::text;
