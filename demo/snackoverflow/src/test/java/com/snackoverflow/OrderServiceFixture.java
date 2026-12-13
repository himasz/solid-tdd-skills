package com.snackoverflow;

import java.time.Clock;

/** Builds the object under test. NOT locked: changes with the wiring. */
final class OrderServiceFixture {
    private OrderServiceFixture() {}

    static OrderService service(Clock clock) {
        return SnackOverflowApp.orderService(clock);
    }
}
