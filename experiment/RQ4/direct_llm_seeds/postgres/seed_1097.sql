CREATE TYPE comp_q AS (s text); SELECT textout(ROW(s)::comp_q::text) FROM (SELECT 'with spaces and ''quotes'''::text AS s) AS q;
