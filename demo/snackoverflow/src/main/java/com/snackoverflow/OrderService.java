package com.snackoverflow;

import java.time.Clock;

/** Places orders and moves them through delivery, by coordinating the parts that do each job. */
public class OrderService {
    private final PriceCalculator prices;
    private final ReceiptPrinter receipts;
    private final Payments payments;
    private final OrderRepository orders;
    private final Notifier messages;

    OrderService(Clock clock, Payments payments, OrderRepository orders, Notifier messages) {
        this.prices = new PriceCalculator(clock);
        this.receipts = new ReceiptPrinter();
        this.payments = payments;
        this.orders = orders;
        this.messages = messages;
    }

    public Order placeOrder(OrderRequest request) {
        if (request.items().isEmpty()) {
            throw new IllegalArgumentException("Cart is empty");
        }
        for (Item item : request.items()) {
            if (item.quantity() < 1) {
                throw new IllegalArgumentException("Quantity must be at least 1: " + item.name());
            }
        }
        PaymentGateway payment = payments.forName(request.paymentMethod());

        long total = prices.totalFor(request.items());

        String status = payment.pay(total);

        long id = orders.save(request.phone(), request.items(), total, status);
        Order order = new Order(id, request.phone(), request.items(), total, status);
        messages.orderConfirmed(order);
        return order;
    }

    public String printReceipt(Order order) { return receipts.print(order); }

    // used by the courier app
    public void pickUp(long orderId) { orders.updateStatus(orderId, "PICKED_UP"); }

    public void markDelivered(long orderId) { orders.updateStatus(orderId, "DELIVERED"); }
}
