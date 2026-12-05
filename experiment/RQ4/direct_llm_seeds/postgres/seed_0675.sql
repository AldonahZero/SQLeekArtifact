CREATE TYPE comp_y AS (a int, b text); CREATE VIEW v_comp_y AS SELECT ROW(2, 'view2')::comp_y::text AS t; SELECT t FROM v_comp_y WHERE t LIKE '%view2%';
