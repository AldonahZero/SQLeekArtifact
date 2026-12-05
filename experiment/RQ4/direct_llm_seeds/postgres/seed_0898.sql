CREATE TYPE comp_r AS (t text); SELECT textout(ROW('quoted ''text''')::comp_r::text);
