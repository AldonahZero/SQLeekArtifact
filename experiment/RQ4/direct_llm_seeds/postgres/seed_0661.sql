CREATE TYPE comp_k AS (x int, y text); CREATE VIEW v_comp_k AS SELECT ROW(7, 'view')::comp_k::text AS txt; SELECT txt FROM v_comp_k;
