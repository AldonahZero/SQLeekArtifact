CREATE TYPE comp_s AS (a int, b text); SELECT (ROW(10, 'cast')::comp_s)::text::varchar;
