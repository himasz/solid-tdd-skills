package com.snackoverflow;

import org.junit.jupiter.api.Test;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import static com.snackoverflow.OrderServicePinTest.MONDAY;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertThrows;

/** OrderService as a coordinator, with fakes at every socket: no vendor simulator, no network, no database. */
class OrderServiceTest {
    static final String PHONE = "+201001234567";
    static final List<Item> CART = List.of(new Item("Koshary", 4500, 1), new Item("Pepsi", 1000, 2));

    final InMemoryOrderRepository orders = new InMemoryOrderRepository();
    final List<Order> notified = new ArrayList<>();
    final List<Long> charged = new ArrayList<>();
    PaymentGateway card = total -> { charged.add(total); return OrderStatus.PAID; };

    OrderService service() {
        PriceCalculator prices = new PriceCalculator(MONDAY);
        PaymentGateway cash = total -> OrderStatus.PAY_ON_DELIVERY;
        return new OrderService(prices, new ReceiptPrinter(prices),
                new Payments(Map.of("card", card, "cash", cash)), orders, notified::add);
    }

    @Test void card_order_is_charged_the_total_saved_with_the_gateway_status_and_the_customer_notified() {
        Order order = service().placeOrder(new OrderRequest(PHONE, CART, "card"));

        assertEquals(new Order(1, PHONE, CART, 6500, "PAID"), order);
        assertEquals(List.of(6500L), charged);
        assertEquals("PAID", orders.statusOf(1));
        assertEquals(List.of(order), notified);
    }

    @Test void failed_payment_saves_and_notifies_nothing() {
        RuntimeException declined = new RuntimeException("declined");
        card = total -> { throw declined; };

        assertSame(declined, assertThrows(RuntimeException.class,
                () -> service().placeOrder(new OrderRequest(PHONE, CART, "card"))));
        assertEquals(0, orders.size());
        assertEquals(List.of(), notified);
    }

    @Test void courier_moves_the_order_to_picked_up_then_delivered() {
        OrderService service = service();
        service.placeOrder(new OrderRequest(PHONE, CART, "cash"));

        service.pickUp(1);
        assertEquals("PICKED_UP", orders.statusOf(1));
        service.markDelivered(1);
        assertEquals("DELIVERED", orders.statusOf(1));
    }
}
