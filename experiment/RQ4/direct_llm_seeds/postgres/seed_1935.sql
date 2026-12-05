CREATE TYPE rec AS (a text, b text); SELECT (rec('foo', 'bar'))::text;
