package com.snackoverflow;

public final class Money {
    private Money() {}

    public static String format(long cents) {
        return String.format("EGP %d.%02d", cents / 100, cents % 100);
    }
}
