package com.snackoverflow;

import com.snackoverflow.vendor.MySqlDatabase;
import com.snackoverflow.vendor.SmsSender;
import com.snackoverflow.vendor.StripeClient;

import java.time.Clock;
import java.util.Map;

/** Composition root: the only place that builds vendor clients and wires the parts. */
final class SnackOverflowApp {
    private SnackOverflowApp() {}

    static OrderService orderService() {
        return orderService(Clock.systemDefaultZone());
    }

    static OrderService orderService(Clock clock) {
        PriceCalculator prices = new PriceCalculator(clock);
        PaymentGateway cash = new CashOnDelivery();
        PaymentGateway card = new StripeGateway(new StripeClient("sk_live_51HxSnackOverflowKey"));
        return new OrderService(
                prices,
                new ReceiptPrinter(prices),
                new Payments(Map.of("cash", cash, "card", card), cash),
                new MySqlOrderRepository(new MySqlDatabase("orders")),
                new SmsNotifier(new SmsSender()));
    }
}
