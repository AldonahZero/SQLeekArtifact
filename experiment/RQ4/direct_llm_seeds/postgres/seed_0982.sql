CREATE TYPE pair AS (k text, v text); SELECT textout(ROW('key', 'value')::pair::text);
