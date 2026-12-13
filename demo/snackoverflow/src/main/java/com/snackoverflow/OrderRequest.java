package com.snackoverflow;

import java.util.List;

/** What the customer app sends. paymentMethod is "cash" or "card". */
public record OrderRequest(String phone, List<Item> items, String paymentMethod) {}
