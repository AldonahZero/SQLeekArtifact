CREATE TYPE comp_h AS (t text, b bool); SELECT textout(ROW('flag', true)::comp_h::text);
