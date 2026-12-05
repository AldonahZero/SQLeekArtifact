CREATE TYPE comp14 AS (t text); SELECT textout(textin(ROW('c')::comp14::text)) UNION ALL SELECT textout(textin(ROW('d')::comp14::text));
