SELECT textout(textin((SELECT string_agg(x, '|') FROM (VALUES ('p'),('q')) AS t(x))));
