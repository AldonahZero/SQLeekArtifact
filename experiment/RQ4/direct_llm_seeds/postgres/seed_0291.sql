CREATE TYPE comp_k AS (t text); SELECT textout(ROW(repeat('x', 1000))::comp_k::text);
