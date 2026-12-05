CREATE TYPE comp12 AS (s text); SELECT textout(ROW('with unicode ' || U&'\00E9')::comp12::text);
