CREATE TYPE comp17 AS (a text); SELECT textout(ROW(COALESCE(NULL, 'fallback'))::comp17::text);
