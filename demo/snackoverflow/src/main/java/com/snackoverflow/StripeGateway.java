package com.snackoverflow;

import com.snackoverflow.vendor.StripeClient;

/** Card payments through Stripe. */
final class StripeGateway implements PaymentGateway {
    private final StripeClient stripe;

    StripeGateway(StripeClient stripe) {
        this.stripe = stripe;
    }

    @Override
    public OrderStatus pay(long totalCents) {
        stripe.charge(totalCents, "EGP");
        return OrderStatus.PAID;
    }
}
