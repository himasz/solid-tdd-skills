package com.snackoverflow;

import com.snackoverflow.vendor.SmsSender;

/** Tells the customer about their order by text message. */
final class SmsNotifier {

    void orderPlaced(Order order) {
        new SmsSender().send(order.phone(),
                "SnackOverflow: order #" + order.id() + " confirmed, total " + Money.format(order.totalCents()));
    }
}
