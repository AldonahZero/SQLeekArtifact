CREATE TYPE comp_m AS (t text, i interval); SELECT textout(ROW('interval', INTERVAL '1 day')::comp_m::text);
