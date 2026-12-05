CREATE TYPE comp_arr AS (arr int[], label text); SELECT (ROW(ARRAY[1,2,3], 'arr'))::comp_arr::text;
