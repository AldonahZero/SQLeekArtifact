CREATE TYPE comp_i AS (a text, b text); CREATE VIEW v_comp_i AS SELECT ROW('x', 'y')::comp_i::text AS t; SELECT textout(t) FROM v_comp_i;
