CREATE TYPE comp7 AS (v text); SELECT textout((SELECT ROW('inner')::comp7::text));
