package com.snackoverflow;

/** Cash: nothing is charged now; the courier collects on delivery. */
class CashOnDelivery implements PaymentGateway {
    @Override
    public String pay(long totalCents) { return "PAY_ON_DELIVERY"; }
}
