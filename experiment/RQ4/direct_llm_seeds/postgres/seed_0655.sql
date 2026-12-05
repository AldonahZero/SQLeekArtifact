CREATE TYPE comp_e AS (arr int[], txt text); SELECT ROW(ARRAY[1,2,3], 'array')::comp_e::text;
