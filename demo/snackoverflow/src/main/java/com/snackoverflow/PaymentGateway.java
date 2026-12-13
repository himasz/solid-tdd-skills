package com.snackoverflow;

/** Takes payment for an order total and returns the order status it results in. */
interface PaymentGateway {
    OrderStatus pay(long totalCents);
}
