CREATE TYPE comp_r AS (t text); SELECT textout(ROW('quote '' single')::comp_r::text);
