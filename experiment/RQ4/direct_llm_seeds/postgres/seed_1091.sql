CREATE TYPE comp_k AS (m text); SELECT textout((SELECT ROW('subquery')::comp_k::text));
