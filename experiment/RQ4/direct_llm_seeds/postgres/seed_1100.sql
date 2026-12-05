CREATE TYPE comp_t AS (a text, b text); SELECT textout(ROW(a, b)::comp_t::text) FROM (SELECT 'left' AS a, 'right' AS b) AS s WHERE a <> b;
