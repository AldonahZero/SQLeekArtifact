CREATE TYPE comp_l AS (a int, b text); SELECT (SELECT ROW(99, 'nested')::comp_l::text) AS nested_text;
