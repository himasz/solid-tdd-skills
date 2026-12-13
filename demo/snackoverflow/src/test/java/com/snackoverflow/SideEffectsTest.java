package com.snackoverflow;

import com.snackoverflow.vendor.VendorSimulator;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

import java.util.List;
import java.util.Map;

import static com.snackoverflow.OrderServiceFixture.*;
import static org.junit.jupiter.api.Assertions.assertEquals;

/** Stage 6: what the outside world sees, with exact values and in order. Pins today's behaviour. */
@ExtendWith(OrderServiceFixture.class)
class SideEffectsTest {

    @Test
    void one_sms_with_the_exact_text() {
        on(MONDAY).placeOrder(cart("card"));

        assertEquals(List.of("+201001234567 | SnackOverflow: order #1 confirmed, total EGP 65.00"),
                VendorSimulator.messages());
    }

    @Test
    void the_order_is_saved_with_exact_values() {
        on(MONDAY).placeOrder(cart("card"));

        assertEquals(Map.of(1L, Map.of("phone", "+201001234567", "items", 2, "total", 6500L, "status", "PAID")),
                VendorSimulator.rows("orders"));
    }

    @Test
    void a_card_order_charges_then_saves_then_texts() {
        on(MONDAY).placeOrder(cart("card"));

        assertEquals(List.of("charge", "insert", "sms"), VendorSimulator.events());
    }

    @Test
    void a_cash_order_saves_then_texts() {
        on(MONDAY).placeOrder(cart("cash"));

        assertEquals(List.of("insert", "sms"), VendorSimulator.events());
    }

    @Test
    void couriers_mark_the_order_picked_up_then_delivered() {
        OrderService monday = on(MONDAY);
        monday.placeOrder(cart("cash"));

        monday.pickUp(1);
        assertEquals("PICKED_UP", VendorSimulator.rows("orders").get(1L).get("status"));

        monday.markDelivered(1);
        assertEquals("DELIVERED", VendorSimulator.rows("orders").get(1L).get("status"));
        assertEquals(List.of("insert", "sms", "update", "update"), VendorSimulator.events());
        assertEquals(1, VendorSimulator.messages().size());
    }
}
