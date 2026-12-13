package com.snackoverflow;

import com.snackoverflow.vendor.VendorSimulator;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.time.DayOfWeek;
import java.time.LocalDate;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

/** LOCKED: pins the public web-layer entry points and their no-arg wiring. */
class ApiPinTest {
    @BeforeEach void start() { VendorSimulator.start(); }
    @AfterEach void stop() { VendorSimulator.stop(); }

    @Test void checkout_places_the_order_and_returns_the_receipt() {
        String receipt = new CustomerApi().checkout(new OrderRequest("+201001234567",
                List.of(new Item("Koshary", 4500, 1), new Item("Pepsi", 1000, 2)), "card"));

        String total = LocalDate.now().getDayOfWeek() == DayOfWeek.FRIDAY ? "EGP 58.50" : "EGP 65.00";
        assertEquals("SnackOverflow receipt #1\n1 x Koshary  EGP 45.00\n2 x Pepsi  EGP 20.00\nTotal: "
                + total + "\n", receipt);
        assertEquals(List.of("charge", "insert", "sms"), VendorSimulator.events());
    }

    @Test void courier_api_updates_the_order_status() {
        new CustomerApi().checkout(new OrderRequest("+201001234567", List.of(new Item("Tea", 999, 1)), "cash"));
        CourierApi courier = new CourierApi();

        courier.pickedUp(1);
        assertEquals("PICKED_UP", VendorSimulator.rows("orders").get(1L).get("status"));
        courier.delivered(1);
        assertEquals("DELIVERED", VendorSimulator.rows("orders").get(1L).get("status"));
    }
}
