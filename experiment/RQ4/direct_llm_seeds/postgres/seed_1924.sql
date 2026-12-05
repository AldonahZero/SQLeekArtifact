CREATE TYPE comp2 AS (a int, b text); CREATE VIEW v_comp AS SELECT ROW(9, 'comp view')::comp2 AS c; SELECT textout(c::text) FROM v_comp;
