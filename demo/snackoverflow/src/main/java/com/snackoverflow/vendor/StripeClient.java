package com.snackoverflow.vendor;

/** Third-party code: the Stripe SDK. Calls the real Stripe API. Not our code: do not modify. */
public class StripeClient {
    private final String apiKey;

    public StripeClient(String apiKey) { this.apiKey = apiKey; }

    /** Charges the customer's card. Returns Stripe's charge id. */
    public String charge(long amountCents, String currency) {
        if (VendorSimulator.isRunning()) {
            return VendorSimulator.charge(amountCents, currency);
        }
        throw new IllegalStateException("No network here: would call api.stripe.com with key "
                + apiKey.substring(0, 8) + "...");
    }
}
