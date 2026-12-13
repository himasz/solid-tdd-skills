package com.snackoverflow;

import com.snackoverflow.vendor.VendorSimulator;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

import java.util.List;

import static com.snackoverflow.OrderServiceFixture.*;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * Stage 7: the web layer's doors, through their public no-arg constructors, as the web layer calls them.
 * They use the real clock, so nothing here depends on the day.
 */
@ExtendWith(OrderServiceFixture.class)
class WebLayerDoorsTest {

    @Test
    void checkout_places_the_order_and_returns_its_receipt() {
        String receipt = new CustomerApi().checkout(cart("cash"));

        assertTrue(receipt.startsWith("SnackOverflow receipt #1\n"
                + "2 x Falafel wrap  EGP 50.00\n"
                + "1 x Cola  EGP 15.00\n"
                + "Total: EGP "), receipt);
        assertEquals(List.of("insert", "sms"), VendorSimulator.events());
        assertEquals("PAY_ON_DELIVERY", VendorSimulator.rows("orders").get(1L).get("status"));
    }

    @Test
    void the_courier_app_updates_the_same_order() {
        new CustomerApi().checkout(cart("cash"));
        CourierApi courier = new CourierApi();

        courier.pickedUp(1);
        assertEquals("PICKED_UP", VendorSimulator.rows("orders").get(1L).get("status"));

        courier.delivered(1);
        assertEquals("DELIVERED", VendorSimulator.rows("orders").get(1L).get("status"));
    }
}
