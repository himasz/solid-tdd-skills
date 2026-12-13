package com.snackoverflow;

import com.snackoverflow.vendor.VendorSimulator;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

import java.time.LocalDateTime;
import java.util.List;

import static com.snackoverflow.OrderServiceFixture.*;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Stage 2: money rules. Pins today's behaviour. */
@ExtendWith(OrderServiceFixture.class)
class MoneyRulesTest {

    @Test
    void friday_orders_are_ten_percent_off() {
        Order order = on(FRIDAY).placeOrder(cart("card"));

        assertEquals(List.of("5850 EGP"), VendorSimulator.charges());
        assertEquals(5850, order.totalCents());
    }

    @Test
    void the_friday_discount_applies_to_cash_too_everywhere_the_total_goes() {
        Order order = on(FRIDAY).placeOrder(cart("cash"));

        assertEquals(5850, order.totalCents());
        assertEquals(5850L, VendorSimulator.rows("orders").get(1L).get("total"));
        assertTrue(VendorSimulator.messages().get(0).endsWith("total EGP 58.50"),
                VendorSimulator.messages().get(0));
    }

    @Test
    void the_friday_discount_cuts_half_cents_off() {
        on(FRIDAY).placeOrder(request(List.of(new Item("Karak tea", 1005, 1)), "card"));

        assertEquals(List.of("904 EGP"), VendorSimulator.charges());
    }

    @Test
    void the_discount_follows_the_cairo_date() {
        on(LocalDateTime.of(2026, 12, 17, 23, 59, 59)).placeOrder(cart("card"));
        on(LocalDateTime.of(2026, 12, 18, 0, 0, 0)).placeOrder(cart("card"));

        assertEquals(List.of("6500 EGP", "5850 EGP"), VendorSimulator.charges());
    }
}
