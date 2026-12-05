CREATE TYPE comp_j AS (p int, q text); CREATE VIEW v_comp_j AS SELECT ROW(42, 'answer')::comp_j::text AS t; SELECT textout(t) FROM v_comp_j WHERE t IS NOT NULL;
