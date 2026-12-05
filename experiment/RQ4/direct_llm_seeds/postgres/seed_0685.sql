CREATE TYPE comp_d AS (arr int[], s text); SELECT textout(ROW(ARRAY[1,2,3], 'arr')::comp_d::text);
