CREATE TYPE comp7 AS (a int, b text); SELECT textout(ROW(6, NULL)::comp7::text::text);
