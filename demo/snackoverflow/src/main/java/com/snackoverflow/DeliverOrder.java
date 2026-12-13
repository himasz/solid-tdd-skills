package com.snackoverflow;

/** What the courier app needs. */
interface DeliverOrder {
    void pickUp(long orderId);

    void markDelivered(long orderId);
}
