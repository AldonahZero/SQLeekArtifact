CREATE TYPE comp_i AS (x text, y text); SELECT textout(ROW('a,b', 'c"d')::comp_i::text);
