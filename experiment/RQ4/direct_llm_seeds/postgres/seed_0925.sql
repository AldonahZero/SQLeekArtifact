CREATE TYPE comp14 AS (t text); SELECT textout(ROW('concat ' || 'text')::comp14::text);
