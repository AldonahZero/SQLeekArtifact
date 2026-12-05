CREATE TYPE pt AS (x int, y int); CREATE VIEW v_pt AS SELECT ROW(3, 4)::pt AS p; SELECT textout(p) FROM v_pt;
