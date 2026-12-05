CREATE TYPE my_comp AS (id int, name text); SELECT textout(ROW(1, 'olivia')::my_comp::text) FROM (SELECT 1) AS t(x) GROUP BY x;
