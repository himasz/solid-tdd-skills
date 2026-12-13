package com.snackoverflow;

import java.util.List;

/** Where orders are kept. Owned by the business side. */
interface OrderRepository {
    /** Saves a new order and returns its id. */
    long save(String phone, List<Item> items, long totalCents, String status);

    void updateStatus(long orderId, String status);
}
