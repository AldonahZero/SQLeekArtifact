CREATE TYPE comp16 AS (a int, b text); SELECT textout(ROW(1, repeat('z', 50))::comp16::text);
