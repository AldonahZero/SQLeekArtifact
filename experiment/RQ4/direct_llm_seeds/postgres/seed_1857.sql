CREATE TYPE nested_comp AS (x int, y text); SELECT textout(ROW(ROW(1, 'inner')::nested_comp, 'outer')::text);
