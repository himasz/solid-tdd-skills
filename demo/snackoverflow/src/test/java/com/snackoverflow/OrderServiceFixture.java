package com.snackoverflow;

import com.snackoverflow.vendor.VendorSimulator;
import org.junit.jupiter.api.extension.AfterEachCallback;
import org.junit.jupiter.api.extension.BeforeEachCallback;
import org.junit.jupiter.api.extension.ExtensionContext;

import java.time.Clock;
import java.time.LocalDateTime;
import java.time.ZoneId;
import java.util.List;

/**
 * Builds the object under test and runs the vendors' simulator around each test.
 * Not locked: this is wiring, and it changes with the refactor. The tests hold inputs and assertions.
 */
final class OrderServiceFixture implements BeforeEachCallback, AfterEachCallback {
    static final ZoneId CAIRO = ZoneId.of("Africa/Cairo");
    static final String PHONE = "+201001234567";
    static final List<Item> CART = List.of(new Item("Falafel wrap", 2500, 2), new Item("Cola", 1500, 1));
    static final LocalDateTime MONDAY = LocalDateTime.of(2026, 12, 14, 13, 0);
    static final LocalDateTime FRIDAY = LocalDateTime.of(2026, 12, 18, 13, 0);

    /** OrderService whose clock stands still at this Cairo time. */
    static OrderService on(LocalDateTime cairoTime) {
        return SnackOverflowApp.orderService(Clock.fixed(cairoTime.atZone(CAIRO).toInstant(), CAIRO));
    }

    static OrderRequest request(List<Item> items, String paymentMethod) {
        return new OrderRequest(PHONE, items, paymentMethod);
    }

    static OrderRequest cart(String paymentMethod) { return request(CART, paymentMethod); }

    @Override public void beforeEach(ExtensionContext context) { VendorSimulator.start(); }

    @Override public void afterEach(ExtensionContext context) { VendorSimulator.stop(); }
}
