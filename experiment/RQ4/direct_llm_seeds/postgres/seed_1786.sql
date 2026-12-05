CREATE TYPE comp6 AS (a int, b int); SELECT textout(textin(ROW(1,2)::comp6::text));
