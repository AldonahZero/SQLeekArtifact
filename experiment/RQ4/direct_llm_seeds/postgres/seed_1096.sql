CREATE TYPE comp_p AS (a int, b text); SELECT textout(ROW(1, 'one')::comp_p::text) AS r1, textout(ROW(2, 'two')::comp_p::text) AS r2;
