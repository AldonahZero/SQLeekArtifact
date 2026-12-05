CREATE TYPE comp_p AS (s text); SELECT textout(ROW('outer')::comp_p::text) FROM (SELECT 1) x;
