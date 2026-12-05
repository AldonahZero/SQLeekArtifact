CREATE TYPE comp_range AS (r int4range); SELECT textout(ROW('[1,10)'::int4range)::comp_range::text);
