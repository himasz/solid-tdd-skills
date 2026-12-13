package com.snackoverflow;

/** Payment: cash was first, card came in month 3. Returns the order status. */
final class Payments {
    private final PaymentGateway card;

    Payments(PaymentGateway card) {
        this.card = card;
    }

    String pay(String paymentMethod, long total) {
        String status;
        if ("card".equals(paymentMethod)) {
            status = card.pay(total);
        } else {
            status = "PAY_ON_DELIVERY";
        }
        return status;
    }
}
