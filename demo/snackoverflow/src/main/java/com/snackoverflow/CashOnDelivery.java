package com.snackoverflow;

/** Cash: nothing to charge now, the courier collects it. */
final class CashOnDelivery implements PaymentGateway {

    @Override
    public String pay(long totalCents) {
        return "PAY_ON_DELIVERY";
    }
}
