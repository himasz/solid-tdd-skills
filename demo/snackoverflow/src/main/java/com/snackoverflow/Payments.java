package com.snackoverflow;

import com.snackoverflow.vendor.StripeClient;

/** Payment: cash was first, card came in month 3. Returns the order status. */
final class Payments {
    private final StripeClient stripe;

    Payments(StripeClient stripe) {
        this.stripe = stripe;
    }

    String pay(String paymentMethod, long total) {
        String status;
        if ("card".equals(paymentMethod)) {
            stripe.charge(total, "EGP");
            status = "PAID";
        } else {
            status = "PAY_ON_DELIVERY";
        }
        return status;
    }
}
