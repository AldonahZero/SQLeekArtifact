CREATE TYPE comp_p AS (v varchar, t text); SELECT ROW('varchar value'::varchar, 'varchar')::comp_p::text;
