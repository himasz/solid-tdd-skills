package com.snackoverflow;

import java.util.Map;

/** Picks the payment gateway for the order's payment method. Returns the order status. */
final class Payments {
    private final Map<String, PaymentGateway> byMethod;
    private final PaymentGateway fallback;

    /** @param fallback used for unknown or missing methods (today: cash, as Month 3 did) */
    Payments(Map<String, PaymentGateway> byMethod, PaymentGateway fallback) {
        this.byMethod = Map.copyOf(byMethod);
        this.fallback = fallback;
    }

    String pay(String paymentMethod, long total) {
        PaymentGateway gateway = paymentMethod == null ? fallback : byMethod.getOrDefault(paymentMethod, fallback);
        return gateway.pay(total);
    }
}
