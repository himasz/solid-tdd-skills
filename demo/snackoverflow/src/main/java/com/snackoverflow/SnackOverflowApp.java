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
        return new OrderService(
                prices,
                new ReceiptPrinter(prices),
                new Payments(Map.of(
                        "cash", new CashOnDelivery(),
                        "card", new StripeGateway(new StripeClient(stripeKey(System.getenv()))))),
                new MySqlOrderRepository(new MySqlDatabase("orders")),
                new SmsNotifier(new SmsSender()));
    }

    static String stripeKey(Map<String, String> env) {
        String key = env.get("STRIPE_KEY");
        if (key == null || key.isBlank()) {
            throw new IllegalStateException("STRIPE_KEY is not set");
        }
        return key;
    }
}
