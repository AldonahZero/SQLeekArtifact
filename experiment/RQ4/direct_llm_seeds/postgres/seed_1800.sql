CREATE TYPE comp20 AS (a int, b text); SELECT textout(textin(ROW(11,'window')::comp20::text)) OVER ();
