package com.snackoverflow;

/** Places orders and moves them through delivery, by coordinating the parts that do each job. */
public class OrderService implements PlaceOrder, DeliverOrder {
    private final PriceCalculator prices;
    private final ReceiptPrinter receipts;
    private final Payments payments;
    private final OrderRepository orders;
    private final Notifier notifier;

    OrderService(PriceCalculator prices, ReceiptPrinter receipts, Payments payments,
                 OrderRepository orders, Notifier notifier) {
        this.prices = prices;
        this.receipts = receipts;
        this.payments = payments;
        this.orders = orders;
        this.notifier = notifier;
    }

    @Override
    public Order placeOrder(OrderRequest request) {
        if (request.items().isEmpty()) {
            throw new IllegalArgumentException("Cart is empty");
        }

        long total = prices.totalFor(request.items());
        OrderStatus status = payments.pay(request.paymentMethod(), total);
        Order order = orders.save(request, total, status);
        notifier.orderPlaced(order);
        return order;
    }

    @Override
    public String printReceipt(Order order) {
        return receipts.print(order);
    }

    @Override
    public void pickUp(long orderId) {
        orders.updateStatus(orderId, OrderStatus.PICKED_UP);
    }

    @Override
    public void markDelivered(long orderId) {
        orders.updateStatus(orderId, OrderStatus.DELIVERED);
    }
}
