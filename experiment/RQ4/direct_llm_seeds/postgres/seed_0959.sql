CREATE TYPE comp3 AS (v text); SELECT textout(textin(ROW('hello')::comp3::text));
