CREATE TYPE comp_t AS (a int, b text); SELECT textout(ROW(1, 'a')::comp_t::text) UNION ALL SELECT textout(ROW(2, 'b')::comp_t::text);
