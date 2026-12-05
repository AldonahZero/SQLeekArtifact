CREATE TYPE comp12 AS (a int, b text); SELECT textout(ROW(1, 'a')::comp12::text || '|' || ROW(2, 'b')::comp12::text);
