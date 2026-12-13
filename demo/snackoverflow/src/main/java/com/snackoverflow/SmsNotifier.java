package com.snackoverflow;

import com.snackoverflow.vendor.SmsSender;

/** Tells the customer about their order by text message. */
final class SmsNotifier implements Notifier {
    private final SmsSender sms;

    SmsNotifier(SmsSender sms) {
        this.sms = sms;
    }

    @Override
    public void orderPlaced(Order order) {
        sms.send(order.phone(),
                "SnackOverflow: order #" + order.id() + " confirmed, total " + Money.format(order.totalCents()));
    }
}
