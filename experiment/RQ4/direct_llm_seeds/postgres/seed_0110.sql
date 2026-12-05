CREATE TYPE comp5 AS (arr int[], b bytea); SELECT (ROW(ARRAY[1,2,3], '\xdeadbeef'::bytea)::comp5)::text;
