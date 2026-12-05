CREATE TYPE comp_h AS (k text, v text); SELECT textout(ROW(k, v)::comp_h::text) FROM (VALUES ('key', 'value')) AS src(k, v);
