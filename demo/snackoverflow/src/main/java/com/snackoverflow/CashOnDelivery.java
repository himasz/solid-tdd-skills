package com.snackoverflow;

/** Cash: nothing to charge now, the courier collects it. */
final class CashOnDelivery implements PaymentGateway {

    @Override
    public OrderStatus pay(long totalCents) {
        return OrderStatus.PAY_ON_DELIVERY;
    }
}
