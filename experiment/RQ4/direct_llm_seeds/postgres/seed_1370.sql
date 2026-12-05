CREATE TYPE mycomp AS (a int, b text); WITH c AS (SELECT mycomp(1, 'cte') AS m) SELECT textout(m::text::text) FROM c;
