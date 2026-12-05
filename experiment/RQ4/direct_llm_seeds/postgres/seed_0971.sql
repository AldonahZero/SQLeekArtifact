CREATE TYPE comp15 AS (t text); SELECT textout(textin(ROW('e')::comp15::text)) FROM generate_series(1,3);
