CREATE TYPE comp1 AS (v text); SELECT textout(textin(ROW('nested value')::comp1::text));
