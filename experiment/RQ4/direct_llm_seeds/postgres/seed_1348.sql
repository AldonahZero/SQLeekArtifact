CREATE TYPE arr_t AS (nums int[], label text); SELECT textout(ROW(ARRAY[1,2,3], 'arr')::arr_t);
