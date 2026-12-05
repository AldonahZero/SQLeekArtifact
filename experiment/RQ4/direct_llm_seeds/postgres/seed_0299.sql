CREATE TYPE comp_s AS (t text); SELECT textout(ROW('dollar $ sign')::comp_s::text);
