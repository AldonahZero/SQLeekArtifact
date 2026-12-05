CREATE TYPE comp AS (x int, y text); CREATE VIEW comp_view AS SELECT ROW(1, 'view text')::comp AS c; SELECT textout(c::text::text) FROM comp_view;
