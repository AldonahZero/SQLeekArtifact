CREATE TYPE comp_g AS (s text, arr int[]); SELECT textout(ROW('arr', ARRAY[1,2,3])::comp_g::text);
