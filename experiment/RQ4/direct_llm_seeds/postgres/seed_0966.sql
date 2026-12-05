CREATE TYPE comp10 AS (t text); SELECT textout(textin((SELECT ROW('nested')::comp10::text)));
