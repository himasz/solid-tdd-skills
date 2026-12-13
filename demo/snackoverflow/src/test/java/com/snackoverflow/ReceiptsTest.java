package com.snackoverflow;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

import static com.snackoverflow.OrderServiceFixture.*;
import static org.junit.jupiter.api.Assertions.assertEquals;

/** Stage 3: receipts. Pins today's behaviour. */
@ExtendWith(OrderServiceFixture.class)
class ReceiptsTest {

    @Test
    void a_monday_receipt_lists_each_line_and_the_total() {
        OrderService monday = on(MONDAY);
        Order order = monday.placeOrder(cart("card"));

        assertEquals("SnackOverflow receipt #1\n"
                + "2 x Falafel wrap  EGP 50.00\n"
                + "1 x Cola  EGP 15.00\n"
                + "Total: EGP 65.00\n", monday.printReceipt(order));
    }

    @Test
    void a_friday_receipt_shows_undiscounted_lines_and_a_discounted_total() {
        OrderService friday = on(FRIDAY);
        Order order = friday.placeOrder(cart("card"));

        assertEquals("SnackOverflow receipt #1\n"
                + "2 x Falafel wrap  EGP 50.00\n"
                + "1 x Cola  EGP 15.00\n"
                + "Total: EGP 58.50\n", friday.printReceipt(order));
    }
}
