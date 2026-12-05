CREATE TYPE nested_comp AS (id int, info text); SELECT (ROW(1, (ROW(2, 'deep'))::text))::nested_comp::text;
