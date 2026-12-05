CREATE TYPE comp_r AS (a text, b text); CREATE VIEW v_comp_r AS SELECT ROW('v1', 'v2')::comp_r::text AS t; SELECT textout(t) FROM v_comp_r UNION ALL SELECT textout('plain'::text);
