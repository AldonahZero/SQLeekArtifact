CREATE TYPE comp_e AS (arr int[], txt text); SELECT textout(ROW(ARRAY[1,2,3], 'arr')::comp_e::text);
