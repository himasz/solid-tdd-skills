package com.snackoverflow;

import org.junit.jupiter.api.Test;

import java.util.List;

import static com.snackoverflow.OrderServicePinTest.FRIDAY;
import static com.snackoverflow.OrderServicePinTest.MONDAY;
import static org.junit.jupiter.api.Assertions.assertEquals;

class PriceCalculatorTest {
    static final List<Item> CART = List.of(new Item("Koshary", 4500, 1), new Item("Pepsi", 1000, 2));

    @Test void adds_up_price_times_quantity() {
        assertEquals(6500, new PriceCalculator(MONDAY).totalFor(CART));
    }

    @Test void takes_ten_percent_off_on_fridays() {
        assertEquals(5850, new PriceCalculator(FRIDAY).totalFor(CART));
    }
}
