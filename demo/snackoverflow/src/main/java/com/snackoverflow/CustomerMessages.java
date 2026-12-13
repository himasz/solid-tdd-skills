package com.snackoverflow;

import com.snackoverflow.vendor.SmsSender;

/** Tells the customer about their order. */
class CustomerMessages {

    void orderConfirmed(Order order) {
        new SmsSender().send(order.phone(),
                "SnackOverflow: order #" + order.id() + " confirmed, total " + Money.format(order.totalCents()));
    }
}
