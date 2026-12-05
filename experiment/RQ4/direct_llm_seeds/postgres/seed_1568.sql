CREATE TYPE comp_bytea AS (b bytea); SELECT textout(ROW('\xDEADBEEF'::bytea)::comp_bytea::text);
