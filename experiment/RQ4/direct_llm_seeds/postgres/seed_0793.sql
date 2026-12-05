CREATE TYPE v_t AS (v varchar(10)); SELECT textout(ROW('varchar'::varchar(10))::v_t::text);
