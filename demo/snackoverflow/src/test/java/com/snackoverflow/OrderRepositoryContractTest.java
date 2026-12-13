package com.snackoverflow;

import com.snackoverflow.vendor.MySqlDatabase;
import com.snackoverflow.vendor.VendorSimulator;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;

/** What OrderService relies on from every order repository, the test fake included. */
class OrderRepositoryContractTest {
    static final List<Item> CART = List.of(new Item("Koshary", 4500, 1), new Item("Pepsi", 1000, 2));

    abstract static class Contract {
        abstract OrderRepository repository();

        /** Hook to look inside; not a production method (moves.md: observe through a hook). */
        abstract String statusOf(long orderId);

        @BeforeEach void start() { VendorSimulator.start(); }
        @AfterEach void stop() { VendorSimulator.stop(); }

        @Test void save_returns_the_order_with_a_new_id_and_the_given_total_and_status() {
            Order first = repository().save(new OrderRequest("+201001234567", CART, "card"), 6500, OrderStatus.PAID);
            Order second = repository().save(new OrderRequest("+201112223334", CART, "cash"), 6500, OrderStatus.PAY_ON_DELIVERY);

            assertEquals(new Order(first.id(), "+201001234567", CART, 6500, "PAID"), first);
            assertNotEquals(first.id(), second.id());
            assertEquals("PAID", statusOf(first.id()));
        }

        @Test void update_status_changes_only_that_order() {
            Order first = repository().save(new OrderRequest("+201001234567", CART, "cash"), 6500, OrderStatus.PAY_ON_DELIVERY);
            Order second = repository().save(new OrderRequest("+201112223334", CART, "cash"), 6500, OrderStatus.PAY_ON_DELIVERY);

            repository().updateStatus(first.id(), OrderStatus.PICKED_UP);

            assertEquals("PICKED_UP", statusOf(first.id()));
            assertEquals("PAY_ON_DELIVERY", statusOf(second.id()));
        }
    }

    @Nested class MySql extends Contract {
        final OrderRepository repository = new MySqlOrderRepository(new MySqlDatabase("orders"));

        OrderRepository repository() { return repository; }

        String statusOf(long orderId) { return (String) VendorSimulator.rows("orders").get(orderId).get("status"); }
    }

    @Nested class InMemory extends Contract {
        final InMemoryOrderRepository repository = new InMemoryOrderRepository();

        OrderRepository repository() { return repository; }

        String statusOf(long orderId) { return repository.statusOf(orderId); }
    }
}
