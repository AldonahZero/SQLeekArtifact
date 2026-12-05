CREATE TYPE p_t AS (p text); SELECT textout((SELECT ROW('nested')::p_t)::text);
