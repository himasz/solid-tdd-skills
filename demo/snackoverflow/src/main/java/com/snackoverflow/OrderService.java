package com.snackoverflow;

import com.snackoverflow.vendor.SmsSender;

import java.time.Clock;

/** Month 3 of SnackOverflow. Everything lives here. */
public class OrderService {
    private final PriceCalculator prices;
    private final ReceiptPrinter receipts;
    private final Payments payments = new Payments();
    private final OrderStore orders = new OrderStore();

    public OrderService() { this(Clock.systemDefaultZone()); }

    OrderService(Clock clock) {
        this.prices = new PriceCalculator(clock);
        this.receipts = new ReceiptPrinter(prices);
    }

    public Order placeOrder(OrderRequest request) {
        if (request.items().isEmpty()) {
            throw new IllegalArgumentException("Cart is empty");
        }
        // a missing method still means cash (decided 2026-12-13)
        String method = request.paymentMethod();
        if (method != null && !method.equalsIgnoreCase("card") && !method.equalsIgnoreCase("cash")) {
            throw new IllegalArgumentException("Unknown payment method: " + method);
        }

        long total = prices.totalFor(request.items());

        String status = payments.pay(method, total);

        long id = orders.save(request.phone(), request.items(), total, status);
        Order order = new Order(id, request.phone(), request.items(), total, status);

        // tell the customer
        new SmsSender().send(request.phone(),
                "SnackOverflow: order #" + id + " confirmed, total " + Money.format(total));
        return order;
    }

    public String printReceipt(Order order) { return receipts.print(order); }

    // used by the courier app
    public void pickUp(long orderId) { orders.updateStatus(orderId, "PICKED_UP"); }

    public void markDelivered(long orderId) { orders.updateStatus(orderId, "DELIVERED"); }
}
