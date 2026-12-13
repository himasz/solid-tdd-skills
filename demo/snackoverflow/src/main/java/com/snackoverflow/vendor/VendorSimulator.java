package com.snackoverflow.vendor;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Third-party code: the vendors' local simulator (think Stripe test mode or LocalStack).
 * While it runs, StripeClient, SmsSender and MySqlDatabase record what they would do in
 * memory instead of calling the real services. Not our code: do not modify.
 */
public final class VendorSimulator {
    private static boolean running;
    private static boolean declineCards;
    private static final List<String> events = new ArrayList<>();
    private static final List<String> charges = new ArrayList<>();
    private static final List<String> messages = new ArrayList<>();
    private static final Map<String, Map<Long, Map<String, Object>>> tables = new LinkedHashMap<>();

    private VendorSimulator() {}

    public static synchronized void start() { reset(); running = true; }

    public static synchronized void stop() { reset(); running = false; }

    public static synchronized boolean isRunning() { return running; }

    /** Makes every card charge fail with CardDeclinedException, like a test card that is always declined. */
    public static synchronized void declineCards(boolean decline) { declineCards = decline; }

    /** Everything the vendors were asked to do, in order: "charge", "insert", "update", "sms". */
    public static synchronized List<String> events() { return List.copyOf(events); }

    /** Card charges, as "6500 EGP". */
    public static synchronized List<String> charges() { return List.copyOf(charges); }

    /** Text messages, as "+201001234567 | text". */
    public static synchronized List<String> messages() { return List.copyOf(messages); }

    /** Rows of a table by id (ids start at 1 after start()). */
    public static synchronized Map<Long, Map<String, Object>> rows(String table) {
        Map<Long, Map<String, Object>> copy = new LinkedHashMap<>();
        tables.getOrDefault(table, Map.of()).forEach((id, row) -> copy.put(id, Map.copyOf(row)));
        return copy;
    }

    static synchronized String charge(long amountCents, String currency) {
        if (declineCards) throw new CardDeclinedException("Your card was declined.");
        charges.add(amountCents + " " + currency);
        events.add("charge");
        return "ch_sim_" + charges.size();
    }

    static synchronized void sms(String phone, String text) {
        messages.add(phone + " | " + text);
        events.add("sms");
    }

    static synchronized long insert(String table, Map<String, Object> row) {
        Map<Long, Map<String, Object>> t = tables.computeIfAbsent(table, k -> new LinkedHashMap<>());
        long id = t.size() + 1;
        t.put(id, new LinkedHashMap<>(row));
        events.add("insert");
        return id;
    }

    static synchronized void update(String table, long id, String column, Object value) {
        Map<String, Object> row = tables.getOrDefault(table, Map.of()).get(id);
        if (row == null) throw new IllegalArgumentException("No row " + id + " in " + table);
        row.put(column, value);
        events.add("update");
    }

    private static void reset() {
        declineCards = false;
        events.clear();
        charges.clear();
        messages.clear();
        tables.clear();
    }
}
