package com.snackoverflow;

/** Tells the customer what happened to their order. */
interface Notifier {
    void orderPlaced(Order order);
}
