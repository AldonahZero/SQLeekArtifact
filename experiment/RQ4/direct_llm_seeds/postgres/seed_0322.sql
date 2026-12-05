CREATE TYPE arr_holder AS (arr int[], name text); SELECT textout(ROW(ARRAY[1,2,3], 'array')::arr_holder::text::text);
