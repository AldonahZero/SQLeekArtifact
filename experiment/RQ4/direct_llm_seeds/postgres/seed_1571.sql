CREATE TYPE comp_long AS (l text); SELECT textout(ROW(repeat('x', 1000))::comp_long::text);
