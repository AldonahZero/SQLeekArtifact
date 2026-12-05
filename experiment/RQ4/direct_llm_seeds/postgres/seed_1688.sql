SELECT textout(('concat ' || (SELECT string_agg(t, ',') FROM (VALUES ('a'),('b'),('c')) AS v(t)))::text);
