CREATE TYPE comp14 AS (s text); SELECT textout(ROW('with emoji ' || U&'\01F600')::comp14::text);
