package com.snackoverflow;

/** Takes payment for an order and says its status. */
class Payments {
    private final PaymentGateway card;

    Payments(PaymentGateway card) { this.card = card; }

    /** Unknown names never get here: placeOrder rejects them first. */
    String pay(String method, long totalCents) {
        // payment: cash was first, card came in month 3
        String status;
        if ("card".equalsIgnoreCase(method)) {
            status = card.pay(totalCents);
        } else {
            status = "PAY_ON_DELIVERY";
        }
        return status;
    }
}
