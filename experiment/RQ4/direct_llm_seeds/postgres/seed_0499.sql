CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'a')::comp::text) FROM (SELECT 1) s WHERE s.column1 = 1 AND s.column1 = 1 AND s.column1 = 1 AND s.column1 = 1 AND s.column1 = 1;
