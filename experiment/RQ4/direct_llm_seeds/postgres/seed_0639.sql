CREATE TYPE vcomp AS (a int, b text); CREATE VIEW v_comp AS SELECT ROW(9, 'viewcomp')::vcomp AS c; SELECT textout(c::text) FROM v_comp;
