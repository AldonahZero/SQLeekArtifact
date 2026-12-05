CREATE TYPE my_comp AS (id int, name text); SELECT textout(ROW(1, 'ivan')::my_comp::text) UNION ALL SELECT textout(ROW(2, 'judy')::my_comp::text);
