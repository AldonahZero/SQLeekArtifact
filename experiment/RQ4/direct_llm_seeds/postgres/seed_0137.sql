SELECT textout(textin((SELECT string_agg(x, ',') FROM (VALUES ('a'),('b'),('c')) s(x))));
