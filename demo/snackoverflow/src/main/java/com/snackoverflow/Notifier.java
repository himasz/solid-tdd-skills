package com.snackoverflow;

/** Tells the customer about their order. Owned by the business side. */
interface Notifier {
    void orderConfirmed(Order order);
}
