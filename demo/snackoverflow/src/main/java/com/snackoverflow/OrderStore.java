package com.snackoverflow;

import com.snackoverflow.vendor.MySqlDatabase;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Saves orders and changes their status. */
class OrderStore {
    // one client for every call (today: one per call); it holds only the table name
    private final MySqlDatabase db = new MySqlDatabase("orders");

    /** Saves a new order row and returns its id. "items" is the number of lines, not of snacks. */
    long save(String phone, List<Item> items, long totalCents, String status) {
        Map<String, Object> row = new LinkedHashMap<>();
        row.put("phone", phone);
        row.put("items", items.size());
        row.put("total", totalCents);
        row.put("status", status);
        return db.insert(row);
    }

    void updateStatus(long orderId, String status) {
        db.update(orderId, "status", status);
    }
}
