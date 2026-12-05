CREATE TYPE comp AS (a int, b text); SELECT textout(ROW(1, 'x')::comp::text) FROM (SELECT ROW(1, 'x')::comp AS c) s WHERE (s.c).a = 1 AND (s.c).b = 'x';
