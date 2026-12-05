SELECT textout((SELECT t FROM (VALUES ('nested value'::text)) AS v(t)));
