package com.snackoverflow;

/** The receipt's layout. Recomputes the total with the price rule, on the day it is printed. */
class ReceiptPrinter {
    private final PriceCalculator prices;

    ReceiptPrinter(PriceCalculator prices) { this.prices = prices; }

    String print(Order order) {
        long total = prices.totalFor(order.items());  // recomputed with the print day, on purpose
        StringBuilder receipt = new StringBuilder("SnackOverflow receipt #" + order.id() + "\n");
        for (Item item : order.items()) {
            receipt.append(item.quantity()).append(" x ").append(item.name()).append("  ")
                   .append(Money.format(item.priceCents() * item.quantity())).append("\n");
        }
        receipt.append("Total: ").append(Money.format(total)).append("\n");
        return receipt.toString();
    }
}
