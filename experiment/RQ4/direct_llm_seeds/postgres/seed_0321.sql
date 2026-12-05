SELECT textout(ROW(ROW(1, 'inner')::record, 'outer')::record::text::text);
