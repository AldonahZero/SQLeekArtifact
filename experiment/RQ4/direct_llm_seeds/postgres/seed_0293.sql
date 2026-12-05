CREATE TYPE comp_m AS (t text); SELECT textout(ROW('backslash \\ test')::comp_m::text);
