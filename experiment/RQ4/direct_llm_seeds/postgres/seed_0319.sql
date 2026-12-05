CREATE TYPE deep AS (x int, y text); CREATE VIEW v_deep AS SELECT ROW(1, 'deep')::deep::text AS d; SELECT textout(d::text) FROM v_deep;
