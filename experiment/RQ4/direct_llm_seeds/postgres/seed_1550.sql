CREATE TYPE k_t AS (k text); WITH c AS (SELECT ROW('cte'::text)::k_t AS v) SELECT textout(v::text) FROM c;
