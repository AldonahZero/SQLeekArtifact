CREATE TYPE comp10 AS (x text, y int, z text); SELECT textout(ROW('start', 5, 'end')::comp10::text);
