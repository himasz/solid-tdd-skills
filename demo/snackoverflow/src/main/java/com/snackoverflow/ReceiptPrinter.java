package com.snackoverflow;

/** Receipt text the customer sees. */
final class ReceiptPrinter {

    String print(Order order) {
        StringBuilder receipt = new StringBuilder("SnackOverflow receipt #" + order.id() + "\n");
        for (Item item : order.items()) {
            receipt.append(item.quantity()).append(" x ").append(item.name()).append("  ")
                   .append(Money.format(item.priceCents() * item.quantity())).append("\n");
        }
        receipt.append("Total: ").append(Money.format(order.totalCents())).append("\n");
        return receipt.toString();
    }
}
