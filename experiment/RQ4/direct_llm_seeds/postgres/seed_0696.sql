CREATE TYPE comp_o AS (t text, v varchar(10)); SELECT textout(ROW('varchar', 'abc'::varchar(10))::comp_o::text);
