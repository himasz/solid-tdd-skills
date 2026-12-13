package com.snackoverflow;

import com.snackoverflow.vendor.StripeClient;
import com.snackoverflow.vendor.VendorSimulator;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;

import java.util.EnumSet;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertTrue;

/** What Payments relies on from every gateway. */
class PaymentGatewayContractTest {

    abstract static class Contract {
        abstract PaymentGateway gateway();

        @BeforeEach void start() { VendorSimulator.start(); }
        @AfterEach void stop() { VendorSimulator.stop(); }

        @Test void returns_a_status_an_order_can_be_saved_with() {
            assertTrue(EnumSet.of(OrderStatus.PAID, OrderStatus.PAY_ON_DELIVERY).contains(gateway().pay(6500)));
        }

        @Test void charges_the_total_at_most_once_and_never_another_amount() {
            gateway().pay(6500);
            List<String> charges = VendorSimulator.charges();
            assertTrue(charges.isEmpty() || charges.equals(List.of("6500 EGP")), charges.toString());
        }
    }

    @Nested class Cash extends Contract {
        PaymentGateway gateway() { return new CashOnDelivery(); }
    }

    @Nested class Stripe extends Contract {
        PaymentGateway gateway() { return new StripeGateway(new StripeClient("sk_test_contract")); }
    }
}
