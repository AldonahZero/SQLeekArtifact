CREATE TYPE comp7 AS (arr int[], t text); SELECT textout(textin(ROW(ARRAY[1,2,3], 'array')::comp7::text));
