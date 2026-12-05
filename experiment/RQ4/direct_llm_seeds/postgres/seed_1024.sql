CREATE TYPE comp13 AS (s text); SELECT textout(ROW('with null byte' || chr(0))::comp13::text);
