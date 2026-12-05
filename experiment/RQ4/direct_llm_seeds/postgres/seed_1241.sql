SELECT textout((SELECT t FROM (VALUES ('subquery'::text)) AS v(t)));
