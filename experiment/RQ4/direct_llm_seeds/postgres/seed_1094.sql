CREATE TYPE comp_n AS (a text, b text); SELECT textout(ROW(a, b)::comp_n::text) FROM (SELECT 'first' AS a, 'second' AS b) AS s;
