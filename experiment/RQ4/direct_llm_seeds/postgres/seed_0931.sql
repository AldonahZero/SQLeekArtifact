CREATE TYPE comp1 AS (a int, b text); SELECT textout(ROW(1, 'x')::comp1::text::textin);
