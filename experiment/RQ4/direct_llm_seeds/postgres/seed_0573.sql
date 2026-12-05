CREATE TYPE pair2 AS (k text, v text); SELECT textout(ROW('key', 'value')::pair2::text::text);
