package com.snackoverflow.vendor;

/** Thrown by StripeClient when the bank declines the card. Not our code: do not modify. */
public class CardDeclinedException extends RuntimeException {
    public CardDeclinedException(String message) { super(message); }
}
