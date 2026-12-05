CREATE TYPE comp6 AS (a int, b text); SELECT (comp6(1, 'a'))::text INTERSECT SELECT (comp6(1, 'a'))::text;
