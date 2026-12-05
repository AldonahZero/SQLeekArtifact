CREATE TYPE arr_t AS (xs int[], s text); SELECT textout(ROW(ARRAY[1,2,3], 'arr')::arr_t::text);
