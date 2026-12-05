CREATE TYPE comp4 AS (val text); SELECT textout(((ROW('quoted "value"')::comp4)::text)::textin);
