package com.snackoverflow;

import java.time.Clock;
import java.time.DayOfWeek;
import java.time.LocalDate;
import java.util.List;

/** The shop's price rule: add up the cart, 10% off on Fridays (half-cents cut off). */
class PriceCalculator {
    private final Clock clock;

    PriceCalculator(Clock clock) { this.clock = clock; }

    long totalFor(List<Item> items) {
        long total = 0;
        for (Item item : items) {
            total += item.priceCents() * item.quantity();
        }
        if (LocalDate.now(clock).getDayOfWeek() == DayOfWeek.FRIDAY) {
            total = total * 90 / 100;
        }
        return total;
    }
}
