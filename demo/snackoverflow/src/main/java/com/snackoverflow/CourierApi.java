package com.snackoverflow;

/** Called by the courier app. */
public class CourierApi {
    private final OrderService orders = new OrderService();

    public void pickedUp(long orderId) { orders.pickUp(orderId); }

    public void delivered(long orderId) { orders.markDelivered(orderId); }
}
