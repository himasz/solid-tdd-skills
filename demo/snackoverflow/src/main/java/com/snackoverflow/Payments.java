package com.snackoverflow;

import com.snackoverflow.vendor.StripeClient;

/** Takes payment for an order and says its status. */
class Payments {

    /** Unknown names never get here: placeOrder rejects them first. */
    String pay(String method, long totalCents) {
        // payment: cash was first, card came in month 3
        String status;
        if ("card".equalsIgnoreCase(method)) {
            StripeClient stripe = new StripeClient("sk_live_51HxSnackOverflowKey");
            stripe.charge(totalCents, "EGP");
            status = "PAID";
        } else {
            status = "PAY_ON_DELIVERY";
        }
        return status;
    }
}
