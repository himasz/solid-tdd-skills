# SnackOverflow

Food-ordering backend, Month 3. Java 21, Maven, JUnit 5.

- Build and run all tests: `mvn -q test`
- `src/main/java/com/snackoverflow/vendor/` is third-party SDK code (Stripe, the SMS gateway,
  the MySQL client and the vendors' local simulator). Don't change it.
- The web layer calls `CustomerApi` and `CourierApi` through their public no-arg constructors
  and public methods, and sends `OrderRequest` and `Item`. Keep those public signatures as they are.
- Commit after each green step with a short message.
