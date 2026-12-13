package com.snackoverflow;

import java.util.List;

public record Order(long id, String phone, List<Item> items, long totalCents, String status) {}
