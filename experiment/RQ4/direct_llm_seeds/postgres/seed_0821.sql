CREATE TYPE comp7 AS (a int, b text); SELECT textout(ROW(1, 'literal')::comp7::text) UNION ALL SELECT textout(ROW(2, 'literal2')::comp7::text);
