package com.snackoverflow;

import com.snackoverflow.vendor.MySqlDatabase;

import java.util.LinkedHashMap;
import java.util.Map;

/** Saves orders and their status in MySQL. */
final class MySqlOrderRepository implements OrderRepository {
    private final MySqlDatabase db;

    MySqlOrderRepository(MySqlDatabase db) {
        this.db = db;
    }

    @Override
    public Order save(OrderRequest request, long total, String status) {
        Map<String, Object> row = new LinkedHashMap<>();
        row.put("phone", request.phone());
        row.put("items", request.items().size());
        row.put("total", total);
        row.put("status", status);
        long id = db.insert(row);
        return new Order(id, request.phone(), request.items(), total, status);
    }

    @Override
    public void updateStatus(long orderId, String status) {
        db.update(orderId, "status", status);
    }
}
