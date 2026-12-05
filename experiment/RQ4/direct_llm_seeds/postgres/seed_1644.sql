CREATE TYPE comp10 AS (a int, b text); SELECT textout(ROW(8, repeat('x', 500))::comp10::text::text);
