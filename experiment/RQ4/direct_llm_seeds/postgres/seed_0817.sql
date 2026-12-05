CREATE TYPE comp3 AS (a int, b text); CREATE VIEW v_comp AS SELECT ROW(1, 'view')::comp3 AS c; SELECT textout(c::text) FROM v_comp;
