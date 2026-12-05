CREATE TYPE comp_s AS (n int); SELECT textout(ROW(n)::comp_s::text) FROM generate_series(1, 3) AS g(n);
