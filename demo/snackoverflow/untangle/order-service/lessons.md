# Lessons: order-service

- 2026-12-13 · write-tests stage 1 · the first run reported 33 tests from classes that don't exist in src (OrderServicePinTest, PriceCalculatorTest, …) · stale compiled classes from an earlier run sat in the gitignored target/ and surefire ran them · `mvn clean`, then only the real tests ran · check the test count matches the source files after a run; use `mvn -q clean test` before every commit and gate
