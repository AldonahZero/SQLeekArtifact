CREATE TYPE comp_n AS (a text, b text); CREATE VIEW v_comp_n AS SELECT ROW('v1', 'v2')::comp_n::text AS t; SELECT textout(t) FROM v_comp_n;
