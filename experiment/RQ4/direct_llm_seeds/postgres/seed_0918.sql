CREATE TYPE comp7 AS (arr int[], t text); SELECT textout(ROW(ARRAY[1,2,3], 'ints')::comp7::text);
