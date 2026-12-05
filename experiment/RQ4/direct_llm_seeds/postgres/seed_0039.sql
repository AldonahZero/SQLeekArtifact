CREATE TYPE nested_comp AS (a int, b text); SELECT textout(ROW(ROW(1, 'x')::nested_comp, 'outer')::text);
