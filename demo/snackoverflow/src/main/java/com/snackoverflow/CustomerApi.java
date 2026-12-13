package com.snackoverflow;

/** Called by the customer app. */
public class CustomerApi {
    private final OrderService orders = new OrderService();

    public String checkout(OrderRequest request) {
        Order order = orders.placeOrder(request);
        return orders.printReceipt(order);
    }
}
