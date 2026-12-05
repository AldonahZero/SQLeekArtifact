CREATE TYPE comp_t AS (a int, b text); SELECT textout(ROW(1, 'x')::comp_t::text) FROM generate_series(1,1);
