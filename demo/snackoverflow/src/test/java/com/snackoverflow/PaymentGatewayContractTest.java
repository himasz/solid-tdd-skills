package com.snackoverflow;

import com.snackoverflow.vendor.StripeClient;
import com.snackoverflow.vendor.VendorSimulator;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;

import java.util.List;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

/**
 * What every PaymentGateway promises, so Payments can hand out any of them.
 * A new payment method adds one @Nested class here. Not locked: these are new tests for new parts.
 */
@ExtendWith(OrderServiceFixture.class)
class PaymentGatewayContractTest {

    abstract static class Contract {
        abstract PaymentGateway gateway();

        @Test
        void paying_returns_a_status() {
            String status = gateway().pay(6500);

            assertNotNull(status);
            assertFalse(status.isBlank());
        }

        @Test
        void paying_never_saves_or_texts() {
            gateway().pay(6500);

            assertFalse(VendorSimulator.events().contains("insert"));
            assertFalse(VendorSimulator.events().contains("sms"));
        }

        @Test
        void paying_charges_at_most_once_and_exactly_the_total() {
            gateway().pay(6500);

            List<String> charges = VendorSimulator.charges();
            assertTrue(charges.isEmpty() || charges.equals(List.of("6500 EGP")), charges.toString());
        }
    }

    @Nested
    class Stripe extends Contract {
        @Override PaymentGateway gateway() { return new StripeGateway(new StripeClient("sk_test_contract")); }
    }

    @Nested
    class Cash extends Contract {
        @Override PaymentGateway gateway() { return new CashOnDelivery(); }
    }
}
