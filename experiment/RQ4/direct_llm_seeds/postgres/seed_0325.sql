CREATE TYPE bool_text AS (b boolean, t text); SELECT textout(ROW(true, 'true text')::bool_text::text::text);
