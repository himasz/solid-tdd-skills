package com.snackoverflow;

import com.snackoverflow.vendor.MySqlDatabase;
import com.snackoverflow.vendor.SmsSender;
import com.snackoverflow.vendor.StripeClient;

import java.time.Clock;

/** Composition root: the only place that builds vendor clients and wires the parts. */
final class SnackOverflowApp {
    private SnackOverflowApp() {}

    static OrderService orderService() {
        return orderService(Clock.systemDefaultZone());
    }

    static OrderService orderService(Clock clock) {
        PriceCalculator prices = new PriceCalculator(clock);
        return new OrderService(
                prices,
                new ReceiptPrinter(prices),
                new Payments(new StripeGateway(new StripeClient("sk_live_51HxSnackOverflowKey"))),
                new MySqlOrderRepository(new MySqlDatabase("orders")),
                new SmsNotifier(new SmsSender()));
    }
}
