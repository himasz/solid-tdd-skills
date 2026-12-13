package com.snackoverflow;

/** Where orders and their status are kept. */
interface OrderRepository {
    Order save(OrderRequest request, long totalCents, OrderStatus status);

    void updateStatus(long orderId, OrderStatus status);
}
