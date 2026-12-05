SELECT textout(textin(string_agg(x, ',')) ) FROM (VALUES ('a'),('b'),('c')) AS t(x);
