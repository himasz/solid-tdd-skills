package com.snackoverflow;

import com.snackoverflow.vendor.MySqlDatabase;
import com.snackoverflow.vendor.SmsSender;
import com.snackoverflow.vendor.StripeClient;

import java.time.Clock;

/** The composition root: the one place that builds the real parts and wires them together. */
final class SnackOverflowApp {
    private SnackOverflowApp() {}

    /** Production wiring, with the server's clock. */
    static OrderService orderService() { return orderService(Clock.systemDefaultZone()); }

    static OrderService orderService(Clock clock) {
        PaymentGateway card = new StripeGateway(new StripeClient("sk_live_51HxSnackOverflowKey"));
        OrderRepository orders = new MySqlOrderRepository(new MySqlDatabase("orders"));
        return new OrderService(clock, new Payments(card), orders, new SmsNotifier(new SmsSender()));
    }
}
