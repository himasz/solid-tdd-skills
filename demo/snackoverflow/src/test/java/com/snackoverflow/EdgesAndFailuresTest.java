package com.snackoverflow;

import com.snackoverflow.vendor.CardDeclinedException;
import com.snackoverflow.vendor.VendorSimulator;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

import java.util.List;

import static com.snackoverflow.OrderServiceFixture.*;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

/** Stage 4: edges and failures. Pins today's behaviour. */
@ExtendWith(OrderServiceFixture.class)
class EdgesAndFailuresTest {

    @Test
    void a_declined_card_saves_and_sends_nothing() {
        VendorSimulator.declineCards(true);
        OrderService monday = on(MONDAY);

        CardDeclinedException error = assertThrows(CardDeclinedException.class,
                () -> monday.placeOrder(cart("card")));

        assertEquals("Your card was declined.", error.getMessage());
        assertEquals(List.of(), VendorSimulator.events());
    }

    @Test
    void an_empty_cart_is_rejected() {
        OrderService monday = on(MONDAY);

        IllegalArgumentException error = assertThrows(IllegalArgumentException.class,
                () -> monday.placeOrder(request(List.of(), "card")));

        assertEquals("Cart is empty", error.getMessage());
        assertEquals(List.of(), VendorSimulator.events());
    }

    @Test
    void an_unknown_payment_method_is_rejected() {
        // fixed: decided by ebrahimzidan, 2026-12-13 (question 1); was treated as cash
        OrderService monday = on(MONDAY);

        IllegalArgumentException error = assertThrows(IllegalArgumentException.class,
                () -> monday.placeOrder(cart("wallet")));

        assertEquals("Unknown payment method: wallet", error.getMessage());
        assertEquals(List.of(), VendorSimulator.events());
    }

    @Test
    void a_missing_item_list_fails_before_anything_happens() {
        OrderService monday = on(MONDAY);

        assertThrows(NullPointerException.class, () -> monday.placeOrder(request(null, "card")));

        assertEquals(List.of(), VendorSimulator.events());
    }
}
