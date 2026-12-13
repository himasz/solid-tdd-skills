package com.snackoverflow;

import com.snackoverflow.vendor.CardDeclinedException;
import com.snackoverflow.vendor.VendorSimulator;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

/** LOCKED: pins the Month 3 behaviour. Never edit, skip or weaken during the untangle. */
class OrderServicePinTest {
    static final Clock MONDAY = Clock.fixed(Instant.parse("2026-12-14T12:00:00Z"), ZoneOffset.UTC);
    static final Clock FRIDAY = Clock.fixed(Instant.parse("2026-12-18T12:00:00Z"), ZoneOffset.UTC);
    static final String PHONE = "+201001234567";
    static final List<Item> CART = List.of(new Item("Koshary", 4500, 1), new Item("Pepsi", 1000, 2));

    @BeforeEach void start() { VendorSimulator.start(); }
    @AfterEach void stop() { VendorSimulator.stop(); }

    @Test void card_order_on_monday_is_charged_the_full_total_and_paid() {
        Order order = OrderServiceFixture.service(MONDAY).placeOrder(new OrderRequest(PHONE, CART, "card"));

        assertEquals(new Order(1, PHONE, CART, 6500, "PAID"), order);
        assertEquals(List.of("6500 EGP"), VendorSimulator.charges());
    }

    @Test void cash_order_is_not_charged_and_pays_on_delivery() {
        Order order = OrderServiceFixture.service(MONDAY).placeOrder(new OrderRequest(PHONE, CART, "cash"));

        assertEquals(new Order(1, PHONE, CART, 6500, "PAY_ON_DELIVERY"), order);
        assertEquals(List.of(), VendorSimulator.charges());
    }

    @Test void friday_orders_are_ten_percent_off() {
        Order order = OrderServiceFixture.service(FRIDAY).placeOrder(new OrderRequest(PHONE, CART, "card"));

        assertEquals(5850, order.totalCents());
        assertEquals(List.of("5850 EGP"), VendorSimulator.charges());
    }

    @Test void friday_discount_rounds_down_to_whole_cents() {
        Order order = OrderServiceFixture.service(FRIDAY)
                .placeOrder(new OrderRequest(PHONE, List.of(new Item("Tea", 999, 1)), "cash"));

        assertEquals(899, order.totalCents());
    }

    @Test void saves_one_row_with_phone_line_count_total_and_status() {
        OrderServiceFixture.service(MONDAY).placeOrder(new OrderRequest(PHONE, CART, "card"));

        // "items" is the number of cart lines, not the number of units
        assertEquals(Map.of(1L, Map.of("phone", PHONE, "items", 2, "total", 6500L, "status", "PAID")),
                VendorSimulator.rows("orders"));
    }

    @Test void texts_the_customer_the_order_number_and_total() {
        OrderService service = OrderServiceFixture.service(MONDAY);
        service.placeOrder(new OrderRequest(PHONE, CART, "cash"));
        service.placeOrder(new OrderRequest("+201112223334", List.of(new Item("Tea", 999, 1)), "cash"));

        assertEquals(List.of(
                PHONE + " | SnackOverflow: order #1 confirmed, total EGP 65.00",
                "+201112223334 | SnackOverflow: order #2 confirmed, total EGP 9.99"),
                VendorSimulator.messages());
    }

    @Test void card_order_charges_then_saves_then_texts() {
        OrderServiceFixture.service(MONDAY).placeOrder(new OrderRequest(PHONE, CART, "card"));

        assertEquals(List.of("charge", "insert", "sms"), VendorSimulator.events());
    }

    @Test void cash_order_saves_then_texts() {
        OrderServiceFixture.service(MONDAY).placeOrder(new OrderRequest(PHONE, CART, "cash"));

        assertEquals(List.of("insert", "sms"), VendorSimulator.events());
    }

    @Test void declined_card_saves_and_texts_nothing() {
        VendorSimulator.declineCards(true);
        OrderService service = OrderServiceFixture.service(MONDAY);

        assertThrows(CardDeclinedException.class,
                () -> service.placeOrder(new OrderRequest(PHONE, CART, "card")));
        assertEquals(List.of(), VendorSimulator.events());
    }

    @Test void empty_cart_is_rejected_with_no_effects() {
        OrderService service = OrderServiceFixture.service(MONDAY);

        IllegalArgumentException e = assertThrows(IllegalArgumentException.class,
                () -> service.placeOrder(new OrderRequest(PHONE, List.of(), "card")));
        assertEquals("Cart is empty", e.getMessage());
        assertEquals(List.of(), VendorSimulator.events());
    }

    // changed with the user's agreement: unknown or missing methods are rejected instead of becoming cash
    @Test void unknown_or_missing_payment_method_is_rejected_with_no_effects() {
        OrderService service = OrderServiceFixture.service(MONDAY);

        IllegalArgumentException unknown = assertThrows(IllegalArgumentException.class,
                () -> service.placeOrder(new OrderRequest(PHONE, CART, "bitcoin")));
        assertEquals("Unknown payment method: bitcoin", unknown.getMessage());
        IllegalArgumentException missing = assertThrows(IllegalArgumentException.class,
                () -> service.placeOrder(new OrderRequest(PHONE, CART, null)));
        assertEquals("Unknown payment method: null", missing.getMessage());
        assertEquals(List.of(), VendorSimulator.events());
    }

    @Test void receipt_lists_each_line_and_the_total() {
        OrderService service = OrderServiceFixture.service(MONDAY);
        Order order = service.placeOrder(new OrderRequest(PHONE, CART, "card"));

        assertEquals("""
                SnackOverflow receipt #1
                1 x Koshary  EGP 45.00
                2 x Pepsi  EGP 20.00
                Total: EGP 65.00
                """, service.printReceipt(order));
    }

    // changed with the user's agreement: a reprinted receipt shows the total the order was charged
    @Test void monday_order_reprinted_on_friday_shows_the_total_it_was_charged() {
        Order order = OrderServiceFixture.service(MONDAY).placeOrder(new OrderRequest(PHONE, CART, "card"));

        String receipt = OrderServiceFixture.service(FRIDAY).printReceipt(order);

        assertTrue(receipt.endsWith("Total: EGP 65.00\n"), receipt);
        assertEquals(6500, order.totalCents());
    }

    @Test void courier_moves_the_order_to_picked_up_then_delivered() {
        OrderService service = OrderServiceFixture.service(MONDAY);
        service.placeOrder(new OrderRequest(PHONE, CART, "cash"));

        service.pickUp(1);
        assertEquals("PICKED_UP", VendorSimulator.rows("orders").get(1L).get("status"));
        service.markDelivered(1);
        assertEquals("DELIVERED", VendorSimulator.rows("orders").get(1L).get("status"));
        assertEquals(List.of("insert", "sms", "update", "update"), VendorSimulator.events());
    }
}
