CREATE TYPE comp_arr AS (arr int[]); SELECT textout(ROW(ARRAY[1,2,3])::comp_arr::text);
