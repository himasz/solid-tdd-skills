package com.snackoverflow;

import java.util.Map;

/** Picks the payment gateway for the order's payment method. Returns the order status. */
final class Payments {
    private final Map<String, PaymentGateway> byMethod;

    Payments(Map<String, PaymentGateway> byMethod) {
        this.byMethod = Map.copyOf(byMethod);
    }

    OrderStatus pay(String paymentMethod, long total) {
        PaymentGateway gateway = paymentMethod == null ? null : byMethod.get(paymentMethod);
        if (gateway == null) {
            throw new IllegalArgumentException("Unknown payment method: " + paymentMethod);
        }
        return gateway.pay(total);
    }
}
