CREATE TYPE comp_t AS (a int, b text); SELECT textout((SELECT ROW(2, 'nested')::comp_t)::text);
