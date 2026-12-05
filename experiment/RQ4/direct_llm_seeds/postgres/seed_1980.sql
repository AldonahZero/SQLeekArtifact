CREATE TYPE arr_type AS (arr int[]); SELECT (ROW(ARRAY[1,2,3])::arr_type)::text;
