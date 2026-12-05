CREATE TYPE comp15 AS (a int, b text); SELECT (comp15(1, 'k'))::text WINDOW w AS ();
