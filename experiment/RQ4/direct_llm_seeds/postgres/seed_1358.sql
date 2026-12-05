CREATE TYPE nested AS (id int, info mycomp); SELECT (nested(1, mycomp(2, 'inner')))::text;
