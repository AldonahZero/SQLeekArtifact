CREATE TYPE arr_t AS (a int[], t text); SELECT textout(ROW(ARRAY[1,2,3], 'arr')::arr_t::text);
