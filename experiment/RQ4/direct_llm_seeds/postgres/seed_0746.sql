CREATE TYPE comp16 AS (a int, b text); SELECT textout(ROW(1,'a')::comp16::text) || textout(ROW(2,'b')::comp16::text);
