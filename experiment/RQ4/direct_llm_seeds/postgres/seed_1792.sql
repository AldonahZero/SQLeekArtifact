CREATE TYPE comp12 AS (a int, b text); SELECT textout(textin(c::text)) FROM (SELECT ROW(2,'nested')::comp12 AS c) sub;
