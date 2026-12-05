CREATE TYPE comp_v AS (x int, y text); SELECT upper(ROW(1, 'upper')::comp_v::text);
