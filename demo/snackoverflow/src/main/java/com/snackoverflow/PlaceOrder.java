package com.snackoverflow;

/** What the customer app needs. */
interface PlaceOrder {
    Order placeOrder(OrderRequest request);

    String printReceipt(Order order);
}
