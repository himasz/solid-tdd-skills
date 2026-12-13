package com.snackoverflow;

/** Takes payment of an order's total and returns the order's status. Owned by the business side. */
interface PaymentGateway {
    String pay(long totalCents);
}
