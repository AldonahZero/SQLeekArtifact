CREATE TYPE t1 AS (v text); SELECT textout(textin(ROW('quoted ''value''')::t1::text));
