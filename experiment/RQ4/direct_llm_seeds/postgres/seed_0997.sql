CREATE TYPE comp_interval AS (i interval); SELECT textout(ROW('1 day 2 hours'::interval)::comp_interval::text);
