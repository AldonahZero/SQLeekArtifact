CREATE TYPE comp_o AS (x text); SELECT textout(ROW(x)::comp_o::text) FROM (SELECT 'nested'::text AS x) AS inner_q WHERE x LIKE 'n%';
