package com.snackoverflow;

/** The receipt's layout. Shows the total the order was placed for, whenever it is printed. */
class ReceiptPrinter {

    String print(Order order) {
        long total = order.totalCents();
        StringBuilder receipt = new StringBuilder("SnackOverflow receipt #" + order.id() + "\n");
        for (Item item : order.items()) {
            receipt.append(item.quantity()).append(" x ").append(item.name()).append("  ")
                   .append(Money.format(item.priceCents() * item.quantity())).append("\n");
        }
        receipt.append("Total: ").append(Money.format(total)).append("\n");
        return receipt.toString();
    }
}
