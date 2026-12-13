package com.snackoverflow;

import java.util.Map;

/** The payment methods the shop takes, by name. A new method is a new PaymentGateway plus one line of wiring. */
class Payments {
    private final Map<String, PaymentGateway> byName;
    private final PaymentGateway whenMissing;

    Payments(Map<String, PaymentGateway> byName, PaymentGateway whenMissing) {
        this.byName = byName;
        this.whenMissing = whenMissing;
    }

    /** The method with this name, ignoring case. A missing name means cash (decided 2026-12-13). */
    PaymentGateway forName(String method) {
        if (method == null) {
            return whenMissing;
        }
        // equalsIgnoreCase, not toLowerCase + get: the same matching as before the plugs
        for (Map.Entry<String, PaymentGateway> entry : byName.entrySet()) {
            if (entry.getKey().equalsIgnoreCase(method)) {
                return entry.getValue();
            }
        }
        throw new IllegalArgumentException("Unknown payment method: " + method);
    }
}
