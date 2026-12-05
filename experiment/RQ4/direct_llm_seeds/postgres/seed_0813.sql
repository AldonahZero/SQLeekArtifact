CREATE TYPE arr_type AS (arr int[], txt text); SELECT textout(ROW(ARRAY[1,2,3], 'array test')::arr_type::text);
