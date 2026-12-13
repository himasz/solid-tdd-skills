package com.snackoverflow;

import com.snackoverflow.vendor.MySqlDatabase;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Orders in MySQL, table "orders". */
class MySqlOrderRepository implements OrderRepository {
    private final MySqlDatabase db;

    MySqlOrderRepository(MySqlDatabase db) { this.db = db; }

    /** Saves a new order row and returns its id. "items" is the number of lines, not of snacks. */
    @Override
    public long save(String phone, List<Item> items, long totalCents, String status) {
        Map<String, Object> row = new LinkedHashMap<>();
        row.put("phone", phone);
        row.put("items", items.size());
        row.put("total", totalCents);
        row.put("status", status);
        return db.insert(row);
    }

    @Override
    public void updateStatus(long orderId, String status) {
        db.update(orderId, "status", status);
    }
}
