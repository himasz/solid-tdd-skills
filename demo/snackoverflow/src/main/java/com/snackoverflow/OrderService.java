package com.snackoverflow;

/** Places orders and moves them through delivery, by coordinating the parts that do each job. */
public class OrderService {
    private final PriceCalculator prices;
    private final ReceiptPrinter receipts;
    private final Payments payments;
    private final MySqlOrderRepository orders;
    private final SmsNotifier notifier;

    OrderService(PriceCalculator prices, ReceiptPrinter receipts, Payments payments,
                 MySqlOrderRepository orders, SmsNotifier notifier) {
        this.prices = prices;
        this.receipts = receipts;
        this.payments = payments;
        this.orders = orders;
        this.notifier = notifier;
    }

    public Order placeOrder(OrderRequest request) {
        if (request.items().isEmpty()) {
            throw new IllegalArgumentException("Cart is empty");
        }

        long total = prices.totalFor(request.items());
        String status = payments.pay(request.paymentMethod(), total);
        Order order = orders.save(request, total, status);
        notifier.orderPlaced(order);
        return order;
    }

    public String printReceipt(Order order) {
        return receipts.print(order);
    }

    // used by the courier app
    public void pickUp(long orderId) {
        orders.updateStatus(orderId, "PICKED_UP");
    }

    public void markDelivered(long orderId) {
        orders.updateStatus(orderId, "DELIVERED");
    }
}
