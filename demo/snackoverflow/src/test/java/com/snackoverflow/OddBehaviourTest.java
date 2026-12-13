package com.snackoverflow;

import com.snackoverflow.vendor.VendorSimulator;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

import java.util.List;

import static com.snackoverflow.OrderServiceFixture.*;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Stage 5: behaviour that looks wrong or redundant. Each is pinned as it is today, not fixed:
 * see the questions in untangle/order-service/test-plan.md.
 */
@ExtendWith(OrderServiceFixture.class)
class OddBehaviourTest {

    @Test
    void anything_other_than_exactly_card_is_treated_as_cash() {
        // pins current behaviour; looks risky: unknown methods are not rejected (question 1)
        OrderService monday = on(MONDAY);

        Order wallet = monday.placeOrder(cart("wallet"));
        Order missing = monday.placeOrder(cart(null));
        Order upperCase = monday.placeOrder(cart("CARD"));

        assertEquals("PAY_ON_DELIVERY", wallet.status());
        assertEquals("PAY_ON_DELIVERY", missing.status());
        assertEquals("PAY_ON_DELIVERY", upperCase.status());
        assertEquals(List.of(), VendorSimulator.charges());
    }

    @Test
    void a_monday_order_reprinted_on_a_friday_shows_the_discounted_total() {
        // pins current behaviour; looks like a bug: the receipt recomputes with the print day (question 2)
        Order order = on(MONDAY).placeOrder(cart("card"));

        String reprint = on(FRIDAY).printReceipt(order);

        assertTrue(reprint.endsWith("Total: EGP 58.50\n"), reprint);
    }

    @Test
    void a_card_order_of_nothing_is_still_charged() {
        // pins current behaviour; looks wrong: a zero total is accepted and charged (question 3)
        Order order = on(MONDAY).placeOrder(request(List.of(new Item("Cola", 1500, 0)), "card"));

        assertEquals(List.of("0 EGP"), VendorSimulator.charges());
        assertEquals("PAID", order.status());
    }

    @Test
    void the_saved_items_column_counts_lines_not_snacks() {
        on(MONDAY).placeOrder(request(List.of(new Item("Cola", 1500, 3)), "cash"));

        assertEquals(1, VendorSimulator.rows("orders").get(1L).get("items"));
    }

    @Test
    void couriers_can_deliver_an_order_that_was_never_picked_up() {
        // pins current behaviour; looks risky: status changes are not checked (question 4)
        OrderService monday = on(MONDAY);
        monday.placeOrder(cart("cash"));

        monday.markDelivered(1);

        assertEquals("DELIVERED", VendorSimulator.rows("orders").get(1L).get("status"));
    }
}
