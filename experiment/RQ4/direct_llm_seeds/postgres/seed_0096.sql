CREATE TYPE a_t AS (a int[]); SELECT textout(ROW(ARRAY[NULL,1,2])::a_t::text);
