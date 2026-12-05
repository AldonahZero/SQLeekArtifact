CREATE TYPE my_comp AS (id int, name text); SELECT textout(ROW(1, 'niaj')::my_comp::text) FROM (SELECT 1) AS t(x) WHERE x = 1;
