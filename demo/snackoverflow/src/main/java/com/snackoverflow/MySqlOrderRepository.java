package com.snackoverflow;

import com.snackoverflow.vendor.MySqlDatabase;

import java.util.LinkedHashMap;
import java.util.Map;

/** Saves orders and their status in MySQL. */
final class MySqlOrderRepository {

    Order save(OrderRequest request, long total, String status) {
        MySqlDatabase db = new MySqlDatabase("orders");
        Map<String, Object> row = new LinkedHashMap<>();
        row.put("phone", request.phone());
        row.put("items", request.items().size());
        row.put("total", total);
        row.put("status", status);
        long id = db.insert(row);
        return new Order(id, request.phone(), request.items(), total, status);
    }

    void updateStatus(long orderId, String status) {
        new MySqlDatabase("orders").update(orderId, "status", status);
    }
}
