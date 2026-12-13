package com.snackoverflow;

import org.junit.jupiter.api.Test;

import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class SnackOverflowAppTest {

    @Test void stripe_key_comes_from_the_environment() {
        assertEquals("sk_test_abc", SnackOverflowApp.stripeKey(Map.of("STRIPE_KEY", "sk_test_abc")));
    }

    @Test void missing_or_blank_stripe_key_fails_at_startup() {
        IllegalStateException missing = assertThrows(IllegalStateException.class,
                () -> SnackOverflowApp.stripeKey(Map.of()));
        assertEquals("STRIPE_KEY is not set", missing.getMessage());
        assertThrows(IllegalStateException.class, () -> SnackOverflowApp.stripeKey(Map.of("STRIPE_KEY", " ")));
    }
}
