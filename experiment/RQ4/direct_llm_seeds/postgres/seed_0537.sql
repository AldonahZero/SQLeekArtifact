CREATE TYPE t3 AS (arr int[], txt text); SELECT textout(textin(ROW(ARRAY[1,2,3], 'array')::t3::text));
