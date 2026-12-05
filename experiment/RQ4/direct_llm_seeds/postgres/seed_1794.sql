CREATE TYPE comp14 AS (a int, b text); SELECT textout(textin(ROW(4,'join')::comp14::text)) FROM (VALUES (1)) v(x);
