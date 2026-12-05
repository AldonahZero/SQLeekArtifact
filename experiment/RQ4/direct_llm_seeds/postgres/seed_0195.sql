CREATE TYPE y_t AS (y text); WITH c AS (SELECT ROW('cte')::y_t AS r) SELECT textout(r::text) FROM c;
