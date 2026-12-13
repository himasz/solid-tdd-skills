package com.snackoverflow.vendor;

import java.util.Map;

/** Third-party code: the MySQL client. Needs a running MySQL server. Not our code: do not modify. */
public class MySqlDatabase {
    private final String table;

    public MySqlDatabase(String table) { this.table = table; }

    /** Inserts a row and returns the generated id. */
    public long insert(Map<String, Object> row) {
        if (VendorSimulator.isRunning()) {
            return VendorSimulator.insert(table, row);
        }
        throw new IllegalStateException("No MySQL here: would insert into " + table);
    }

    public void update(long id, String column, Object value) {
        if (VendorSimulator.isRunning()) {
            VendorSimulator.update(table, id, column, value);
            return;
        }
        throw new IllegalStateException("No MySQL here: would update " + table);
    }
}
