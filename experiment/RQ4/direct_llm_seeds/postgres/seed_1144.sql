CREATE TYPE my_comp AS (a int, b text); SELECT textout(ROW(14, 'm')::my_comp::text) FROM (SELECT 1) a JOIN (SELECT 1) b ON true;
