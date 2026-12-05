CREATE TYPE comp4 AS (arr int[], s text); SELECT textout(ROW(ARRAY[1,2,3], 'arr')::comp4::text);
