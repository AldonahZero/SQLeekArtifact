CREATE TYPE comp_i AS (i interval, t text); SELECT ROW('1 day'::interval, 'interval')::comp_i::text;
