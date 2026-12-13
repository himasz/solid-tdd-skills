package com.snackoverflow.vendor;

/** Third-party code: the SMS gateway SDK. Sends real text messages. Not our code: do not modify. */
public class SmsSender {

    public void send(String phone, String text) {
        if (VendorSimulator.isRunning()) {
            VendorSimulator.sms(phone, text);
            return;
        }
        throw new IllegalStateException("No network here: would send an SMS to " + phone);
    }
}
