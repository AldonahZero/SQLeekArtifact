CREATE TYPE pt2 AS (x int, y int); CREATE VIEW pt_view AS SELECT ROW(30, 40)::pt2 AS p; SELECT textout(p::text::text) FROM pt_view;
