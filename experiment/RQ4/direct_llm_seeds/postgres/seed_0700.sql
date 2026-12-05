CREATE TYPE comp_s AS (t text, e text); SELECT textout(ROW('empty', '')::comp_s::text);
