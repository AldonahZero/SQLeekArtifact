CREATE TYPE pair AS (k text, v text); SELECT textout(textin(ROW('key', 'value')::pair::text));
