package com.snackoverflow;

/** Receipt text the customer sees. Line prices come from PriceCalculator; the total is what the order was charged. */
final class ReceiptPrinter {
    private final PriceCalculator prices;

    ReceiptPrinter(PriceCalculator prices) {
        this.prices = prices;
    }

    String print(Order order) {
        StringBuilder receipt = new StringBuilder("SnackOverflow receipt #" + order.id() + "\n");
        for (Item item : order.items()) {
            receipt.append(item.quantity()).append(" x ").append(item.name()).append("  ")
                   .append(Money.format(prices.lineTotal(item))).append("\n");
        }
        receipt.append("Total: ").append(Money.format(order.totalCents())).append("\n");
        return receipt.toString();
    }
}
