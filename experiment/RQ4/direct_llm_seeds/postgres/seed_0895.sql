CREATE TYPE comp_o AS (k int, v text); CREATE VIEW v_comp_o AS SELECT ROW(42, 'answer')::comp_o::text AS t; SELECT textout(t) FROM v_comp_o;
