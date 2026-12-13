package com.snackoverflow;

import com.snackoverflow.vendor.SmsSender;

import java.time.Clock;

/** Month 3 of SnackOverflow. Everything lives here. */
public class OrderService {
    private final PriceCalculator prices;
    private final ReceiptPrinter receipts;
    private final Payments payments = new Payments();
    private final MySqlOrderRepository orders = new MySqlOrderRepository();

    public OrderService() {
        this(Clock.systemDefaultZone());
    }

    OrderService(Clock clock) {
        this.prices = new PriceCalculator(clock);
        this.receipts = new ReceiptPrinter(prices);
    }

    public Order placeOrder(OrderRequest request) {
        if (request.items().isEmpty()) {
            throw new IllegalArgumentException("Cart is empty");
        }

        long total = prices.totalFor(request.items());

        String status = payments.pay(request.paymentMethod(), total);

        Order order = orders.save(request, total, status);
        long id = order.id();

        // tell the customer
        new SmsSender().send(request.phone(),
                "SnackOverflow: order #" + id + " confirmed, total " + Money.format(total));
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
