CREATE TYPE p_t AS (p text); SELECT textout((SELECT ROW('sub')::p_t)::text);
