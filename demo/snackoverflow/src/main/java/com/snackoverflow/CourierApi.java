package com.snackoverflow;

/** Called by the courier app. */
public class CourierApi {
    private final OrderService orders = SnackOverflowApp.orderService();

    public void pickedUp(long orderId) { orders.pickUp(orderId); }

    public void delivered(long orderId) { orders.markDelivered(orderId); }
}
