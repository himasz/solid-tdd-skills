package com.snackoverflow;

import com.snackoverflow.vendor.VendorSimulator;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

import java.util.List;

import static com.snackoverflow.OrderServiceFixture.*;
import static org.junit.jupiter.api.Assertions.assertEquals;

/** Stage 1: placing orders. Pins today's behaviour. */
@ExtendWith(OrderServiceFixture.class)
class PlacingOrdersTest {

    @Test
    void a_card_order_on_a_monday_is_charged_the_full_total() {
        Order order = on(MONDAY).placeOrder(cart("card"));

        assertEquals(List.of("6500 EGP"), VendorSimulator.charges());
        assertEquals(new Order(1, "+201001234567", CART, 6500, "PAID"), order);
    }

    @Test
    void card_in_capitals_is_a_card_order() {
        // fixed: decided by ebrahimzidan, 2026-12-13 (question 1); was treated as cash
        Order order = on(MONDAY).placeOrder(cart("CARD"));

        assertEquals(List.of("6500 EGP"), VendorSimulator.charges());
        assertEquals("PAID", order.status());
    }

    @Test
    void a_cash_order_is_not_charged() {
        Order order = on(MONDAY).placeOrder(cart("cash"));

        assertEquals(List.of(), VendorSimulator.charges());
        assertEquals(new Order(1, "+201001234567", CART, 6500, "PAY_ON_DELIVERY"), order);
    }
}
