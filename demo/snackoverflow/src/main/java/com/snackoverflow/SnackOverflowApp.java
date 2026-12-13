package com.snackoverflow;

import java.time.Clock;

/** The composition root: the one place that builds the real parts and wires them together. */
final class SnackOverflowApp {
    private SnackOverflowApp() {}

    /** Production wiring, with the server's clock. */
    static OrderService orderService() { return orderService(Clock.systemDefaultZone()); }

    static OrderService orderService(Clock clock) { return new OrderService(clock); }
}
