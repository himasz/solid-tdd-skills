package com.snackoverflow;

/** Where orders and their status are kept. */
interface OrderRepository {
    Order save(OrderRequest request, long totalCents, String status);

    void updateStatus(long orderId, String status);
}
