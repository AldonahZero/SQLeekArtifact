CREATE TYPE comp_q AS (t text, a int[]); SELECT textout(ROW('array', ARRAY[4,5,6])::comp_q::text);
