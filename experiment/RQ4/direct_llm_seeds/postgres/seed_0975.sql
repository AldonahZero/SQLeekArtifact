CREATE TYPE comp19 AS (t text); SELECT textout(textin(ROW('i')::comp19::text)) FROM (VALUES (1)) v;
