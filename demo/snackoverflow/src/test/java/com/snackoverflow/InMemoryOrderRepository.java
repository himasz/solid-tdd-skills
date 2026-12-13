package com.snackoverflow;

import java.util.LinkedHashMap;
import java.util.Map;

/** Test fake for the OrderRepository socket. Passes OrderRepositoryContractTest. */
final class InMemoryOrderRepository implements OrderRepository {
    private final Map<Long, Order> orders = new LinkedHashMap<>();

    @Override
    public Order save(OrderRequest request, long totalCents, OrderStatus status) {
        Order order = new Order(orders.size() + 1, request.phone(), request.items(), totalCents, status.name());
        orders.put(order.id(), order);
        return order;
    }

    @Override
    public void updateStatus(long orderId, OrderStatus status) {
        Order o = orders.get(orderId);
        orders.put(orderId, new Order(orderId, o.phone(), o.items(), o.totalCents(), status.name()));
    }

    String statusOf(long orderId) {
        return orders.get(orderId).status();
    }

    int size() {
        return orders.size();
    }
}
