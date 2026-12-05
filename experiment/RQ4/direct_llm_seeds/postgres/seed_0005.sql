SELECT (SELECT (ROW(3, 'subquery')::record)::text) AS nested_text;
