"""Tests for values_guard.py. Run from the repo root: python3 -m unittest discover -s tools/tests -v"""

import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
GUARD = os.path.join(REPO, 'write-tests', 'scripts', 'values_guard.py')


class Project(object):
    def __init__(self, files):
        self.root = tempfile.mkdtemp(prefix='vg-')
        for path, text in files.items():
            self.write(path, text)

    def write(self, path, text):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, 'w', encoding='utf-8') as fh:
            fh.write(textwrap.dedent(text).lstrip('\n'))

    def read(self, path):
        with open(os.path.join(self.root, path), encoding='utf-8') as fh:
            return fh.read()

    def replace(self, path, old, new, count=1):
        text = self.read(path)
        assert old in text, (path, old)
        self.write_raw(path, text.replace(old, new, count))

    def write_raw(self, path, text):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, 'w', encoding='utf-8') as fh:
            fh.write(text)

    def remove(self, path):
        os.remove(os.path.join(self.root, path))

    def run(self, *args):
        proc = subprocess.run([sys.executable, GUARD] + list(args), cwd=self.root,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        return proc.returncode, proc.stdout

    def lock(self, tests):
        code, out = self.run('lock', '--tests', tests, '--lock', 'untangle/values.lock')
        assert code == 0, out
        return out

    def check(self):
        return self.run('check', '--lock', 'untangle/values.lock')

    def cleanup(self):
        shutil.rmtree(self.root, ignore_errors=True)


JAVA = {
    'src/test/java/shop/PriceTest.java': '''
        package shop;

        import org.junit.jupiter.api.*;
        import static org.junit.jupiter.api.Assertions.*;

        /** Locked: pins prices. */
        class PriceTest {
            private static final List<Item> CART = List.of(new Item("Falafel wrap", 2500, 2), new Item("Cola", 1500, 1));

            @Test
            @DisplayName("Friday is 10% off")
            void friday_orders_are_ten_percent_off() {
                assertEquals(5850, total(CART, FRIDAY)); // the discount
                assertEquals("Total: EGP 58.50\\n", receipt(CART, FRIDAY));
            }

            @ParameterizedTest
            @CsvSource({"cash, PAY_ON_DELIVERY", "card, PAID"})
            void status_by_method(String method, String status) {
                assertEquals(status, statusFor(method));
            }

            @Test
            void negative_refund_is_rejected() {
                assertThrows(IllegalArgumentException.class, () -> refund(-5));
            }

            @Nested
            class Receipt {
                @Test
                void prints_the_whole_receipt() {
                    assertEquals("""
                        SnackOverflow receipt #1
                        Total: EGP 65.00
                        """, print());
                }
            }
        }
    ''',
}


class JavaTests(unittest.TestCase):
    def setUp(self):
        self.p = Project(JAVA)
        self.f = 'src/test/java/shop/PriceTest.java'
        self.lock_out = self.p.lock('src/test/java')

    def tearDown(self):
        self.p.cleanup()

    def assertOk(self):
        code, out = self.p.check()
        self.assertEqual(code, 0, out)
        return out

    def assertFails(self, *fragments):
        code, out = self.p.check()
        self.assertEqual(code, 1, out)
        for frag in fragments:
            self.assertIn(frag, out)
        return out

    def test_lock_counts_tests(self):
        self.assertIn('locked 4 tests', self.lock_out)

    def test_unchanged_passes(self):
        self.assertOk()

    def test_rename_and_move_to_another_file_passes(self):
        text = self.p.read(self.f)
        start = text.index('    @Test\n    void negative_refund_is_rejected')
        end = text.index('    @Nested')
        moved = text[start:end]
        self.p.write_raw(self.f, text[:start] + text[end:])
        self.p.write_raw('src/test/java/shop/refunds/RefundTest.java',
                         'package shop.refunds;\nclass RefundTest {\n'
                         + moved.replace('negative_refund_is_rejected', 'refunds_below_zero_fail') + '}\n')
        self.assertOk()

    def test_display_name_and_comments_may_change(self):
        self.p.replace(self.f, 'Friday is 10% off', 'Fridays: ten percent off')
        self.p.replace(self.f, '// the discount', '// shop owner rule')
        self.p.replace(self.f, '/** Locked: pins prices. */', '')
        self.assertOk()

    def test_reindented_text_block_passes(self):
        self.p.replace(self.f, '                SnackOverflow receipt #1\n'
                               '                Total: EGP 65.00\n'
                               '                """',
                       '            SnackOverflow receipt #1\n'
                       '            Total: EGP 65.00\n'
                       '            """')
        self.assertOk()

    def test_changed_expected_number_fails(self):
        self.p.replace(self.f, 'assertEquals(5850,', 'assertEquals(6500,')
        out = self.assertFails('PriceTest.friday_orders_are_ten_percent_off', 'values gone: 5850', 'values new:  6500')

    def test_changed_expected_text_fails(self):
        self.p.replace(self.f, 'EGP 58.50', 'EGP 65.00')
        self.assertFails('values gone: "Total: EGP 58.50')

    def test_changed_negative_number_fails(self):
        self.p.replace(self.f, 'refund(-5)', 'refund(5)')
        self.assertFails('negative_refund_is_rejected', 'values gone: -5')

    def test_changed_parameter_row_fails(self):
        self.p.replace(self.f, '"card, PAID"', '"card, CHARGED"')
        self.assertFails('status_by_method')

    def test_changed_text_block_fails(self):
        self.p.replace(self.f, 'Total: EGP 65.00\n                """', 'Total: EGP 60.00\n                """')
        self.assertFails('Receipt.prints_the_whole_receipt')

    def test_changed_cart_in_test_field_fails(self):
        self.p.replace(self.f, '"Falafel wrap", 2500', '"Falafel wrap", 2400')
        self.assertFails('values gone from helpers', '2500')

    def test_disabled_test_fails(self):
        self.p.replace(self.f, '    @Test\n    void negative_refund_is_rejected', '    @Test @Disabled("later")\n    void negative_refund_is_rejected')
        self.assertFails('skip/disable markers went from 0 to 1')

    def test_deleted_test_fails(self):
        text = self.p.read(self.f)
        start = text.index('    @Test\n    void negative_refund_is_rejected')
        end = text.index('    @Nested')
        self.p.write_raw(self.f, text[:start] + text[end:])
        self.assertFails('not found anywhere')

    def test_new_test_is_fine(self):
        self.p.replace(self.f, '    @Nested', '    @Test void cola_costs_15() { assertEquals(1500, price("Cola")); }\n\n    @Nested')
        out = self.assertOk()
        self.assertIn('other tests now: 1', out)


KOTLIN = {
    'src/test/kotlin/shop/PriceSpec.kt': '''
        package shop

        class PriceSpec {
            /* nested /* comment */ still comment */
            @Test
            fun `friday orders are ten percent off`() {
                assertEquals(5850L, total(FRIDAY))
            }

            @Test fun receipt() = assertEquals("""
                Total: EGP 58.50
            """.trimIndent(), receipt())

            @Test
            fun template() {
                val id = 1
                assertEquals("order #${id} confirmed", msg(id))
            }
        }
    ''',
}


class KotlinTests(unittest.TestCase):
    def setUp(self):
        self.p = Project(KOTLIN)
        self.f = 'src/test/kotlin/shop/PriceSpec.kt'
        out = self.p.lock('src/test/kotlin')
        self.assertIn('locked 3 tests', out)

    def tearDown(self):
        self.p.cleanup()

    def test_rename_backtick_name_passes(self):
        self.p.replace(self.f, 'friday orders are ten percent off', 'fridays are cheaper')
        code, out = self.p.check()
        self.assertEqual(code, 0, out)

    def test_same_value_other_spelling_passes(self):
        self.p.replace(self.f, '5850L', '5_850L')
        code, out = self.p.check()
        self.assertEqual(code, 0, out)

    def test_changed_value_fails(self):
        self.p.replace(self.f, '5850L', '5800L')
        code, out = self.p.check()
        self.assertEqual(code, 1, out)
        self.assertIn('PriceSpec.friday orders are ten percent off', out)

    def test_expression_body_value_fails(self):
        self.p.replace(self.f, 'EGP 58.50', 'EGP 65.00')
        code, out = self.p.check()
        self.assertEqual(code, 1, out)
        self.assertIn('PriceSpec.receipt', out)

    def test_template_value_fails(self):
        self.p.replace(self.f, 'order #${id} confirmed', 'order ${id} confirmed')
        code, out = self.p.check()
        self.assertEqual(code, 1, out)
        self.assertIn('PriceSpec.template', out)


PYTHON = {
    'tests/test_prices.py': '''
        """Prices, locked."""
        import pytest

        CART = [("Falafel wrap", 2500, 2), ("Cola", 1500, 1)]


        def test_friday_discount():
            """Friday is 10% off."""
            assert total(CART, "friday") == 5850


        class TestReceipt:
            def test_receipt_total(self):
                assert receipt() == "Total: EGP 58.50\\n"


        @pytest.mark.parametrize("method,status", [("cash", "PAY_ON_DELIVERY"), ("card", "PAID")], ids=["cash", "card"])
        def test_status(method, status):
            assert status_for(method) == status


        def test_negative_refund():
            assert refund(-5) is None
    ''',
    'tests/conftest.py': '''
        import pytest

        @pytest.fixture
        def monday():
            return "2026-12-14"
    ''',
    'app/prices.py': '''
        FRIDAY_DISCOUNT = 10
    ''',
}


class PythonTests(unittest.TestCase):
    def setUp(self):
        self.p = Project(PYTHON)
        self.f = 'tests/test_prices.py'
        out = self.p.lock('tests')
        self.assertIn('locked 4 tests', out)

    def tearDown(self):
        self.p.cleanup()

    def check(self, expected):
        code, out = self.p.check()
        self.assertEqual(code, expected, out)
        return out

    def test_rename_docstring_ids_argnames_pass(self):
        self.p.replace(self.f, 'def test_friday_discount', 'def test_fridays_are_ten_percent_off')
        self.p.replace(self.f, '"""Friday is 10% off."""', '"""Fridays: ten percent off."""')
        self.p.replace(self.f, 'ids=["cash", "card"]', 'ids=["pay later", "pay now"]')
        self.p.replace(self.f, '"method,status"', '"kind,expected"')
        self.p.replace(self.f, 'def test_status(method, status):\n    assert status_for(method) == status',
                       'def test_status(kind, expected):\n    assert status_for(kind) == expected')
        self.check(0)

    def test_move_into_class_passes(self):
        self.p.replace(self.f, 'def test_negative_refund():\n    assert refund(-5) is None\n', '')
        self.p.replace(self.f, 'class TestReceipt:\n',
                       'class TestReceipt:\n    def test_negative_refund(self):\n        assert refund(-5) is None\n\n')
        self.check(0)

    def test_production_code_is_not_watched(self):
        self.p.replace('app/prices.py', '10', '20')
        self.check(0)

    def test_changed_value_fails(self):
        self.p.replace(self.f, '== 5850', '== 6500')
        out = self.check(1)
        self.assertIn('test_friday_discount', out)

    def test_negative_number_fails(self):
        self.p.replace(self.f, 'refund(-5)', 'refund(5)')
        out = self.check(1)
        self.assertIn('values gone: -5', out)

    def test_skip_marker_fails(self):
        self.p.replace(self.f, 'def test_negative_refund', '@pytest.mark.skip(reason="flaky")\ndef test_negative_refund')
        out = self.check(1)
        self.assertIn('skip/disable markers', out)

    def test_cart_change_fails(self):
        self.p.replace(self.f, '("Cola", 1500, 1)', '("Cola", 1400, 1)')
        out = self.check(1)
        self.assertIn('values gone from helpers', out)

    def test_conftest_value_fails(self):
        self.p.replace('tests/conftest.py', '2026-12-14', '2026-12-15')
        out = self.check(1)
        self.assertIn('2026-12-14', out)


JS = {
    'src/prices.test.ts': '''
        import { describe, it, expect, test } from 'vitest';
        const CART = [{ name: 'Falafel wrap', price: 2500, qty: 2 }];

        describe('prices', () => {
          it('friday is ten percent off', () => {
            expect(total(CART, 'friday')).toBe(5850);
            expect(receipt()).toMatch(/Total: EGP 58\\.50/);
          });

          test.each([['cash', 'PAY_ON_DELIVERY'], ['card', 'PAID']])('status for %s', (m, s) => {
            expect(statusFor(m)).toBe(s);
          });

          it(`template ${1} title`, () => {
            expect(msg(1)).toBe(`order #${1} confirmed`);
          });
        });
    ''',
    'src/prices.ts': '''
        export const FRIDAY_DISCOUNT = 10;
    ''',
}


class JsTests(unittest.TestCase):
    def setUp(self):
        self.p = Project(JS)
        self.f = 'src/prices.test.ts'
        out = self.p.lock('src')
        self.assertIn('locked 3 tests', out)

    def tearDown(self):
        self.p.cleanup()

    def check(self, expected):
        code, out = self.p.check()
        self.assertEqual(code, expected, out)
        return out

    def test_titles_and_quote_style_may_change(self):
        self.p.replace(self.f, "describe('prices'", "describe('price rules'")
        self.p.replace(self.f, "it('friday is ten percent off'", 'it("fridays are cheaper"')
        self.p.replace(self.f, "total(CART, 'friday')", 'total(CART, "friday")')
        self.p.replace(self.f, '`template ${1} title`', "'template title'")
        self.check(0)

    def test_production_file_next_to_tests_is_not_watched(self):
        self.p.replace('src/prices.ts', '10', '20')
        self.check(0)

    def test_changed_value_fails(self):
        self.p.replace(self.f, 'toBe(5850)', 'toBe(6500)')
        out = self.check(1)
        self.assertIn('prices > friday is ten percent off', out)

    def test_changed_regex_fails(self):
        self.p.replace(self.f, '58\\.50', '65\\.00')
        self.check(1)

    def test_changed_table_fails(self):
        self.p.replace(self.f, "['card', 'PAID']", "['card', 'CHARGED']")
        out = self.check(1)
        self.assertIn('status for %s', out)

    def test_skip_fails(self):
        self.p.replace(self.f, "it('friday", "it.skip('friday")
        out = self.check(1)
        self.assertIn('skip/disable markers', out)


CSHARP = {
    'Shop.Tests/PriceTests.cs': '''
        using Xunit;
        namespace Shop.Tests;

        public class PriceTests
        {
            [Fact(DisplayName = "Friday is 10% off")]
            public void FridayIsTenPercentOff()
            {
                Assert.Equal(5850, Total(Friday));
            }

            [Theory]
            [InlineData("cash", "PAY_ON_DELIVERY")]
            [InlineData("card", "PAID")]
            public void StatusFor(string method, string status) => Assert.Equal(status, Status(method));

            [Fact]
            public void Verbatim() { Assert.Equal(@"C:\\receipts\\1.txt", Path()); }

            [Fact]
            public void Interpolated() { var id = 1; Assert.Equal($"order #{id} confirmed", Msg(id)); }
        }
    ''',
}


class CSharpTests(unittest.TestCase):
    def setUp(self):
        self.p = Project(CSHARP)
        self.f = 'Shop.Tests/PriceTests.cs'
        out = self.p.lock('Shop.Tests')
        self.assertIn('locked 4 tests', out)

    def tearDown(self):
        self.p.cleanup()

    def check(self, expected):
        code, out = self.p.check()
        self.assertEqual(code, expected, out)
        return out

    def test_names_may_change(self):
        self.p.replace(self.f, 'Friday is 10% off', 'Fridays are cheaper')
        self.p.replace(self.f, 'FridayIsTenPercentOff', 'FridaysAreCheaper')
        self.check(0)

    def test_inline_data_change_fails(self):
        self.p.replace(self.f, '"card", "PAID"', '"card", "CHARGED"')
        out = self.check(1)
        self.assertIn('PriceTests.StatusFor', out)

    def test_skip_fails(self):
        self.p.replace(self.f, '[Fact]\n    public void Verbatim', '[Fact(Skip = "later")]\n    public void Verbatim')
        out = self.check(1)
        self.assertIn('skip/disable markers', out)

    def test_verbatim_change_fails(self):
        self.p.replace(self.f, '1.txt', '2.txt')
        self.check(1)

    def test_interpolated_change_fails(self):
        self.p.replace(self.f, 'order #{id} confirmed', 'order {id} confirmed')
        self.check(1)


GO = {
    'shop/prices_test.go': '''
        package shop

        import "testing"

        func TestFridayDiscount(t *testing.T) {
            cases := []struct {
                day  string
                want int
            }{
                {"fri", 5850},
                {"mon", 6500},
            }
            for _, c := range cases {
                t.Run("day "+c.day, func(t *testing.T) {
                    if got := Total(c.day); got != c.want {
                        t.Errorf("got %d want %d", got, c.want)
                    }
                })
            }
        }

        func TestReceipt(t *testing.T) {
            if Receipt() != `Total: EGP 58.50` {
                t.Fatal("bad receipt")
            }
        }
    ''',
    'shop/prices.go': '''
        package shop

        const fridayDiscount = 10
    ''',
}


class GoTests(unittest.TestCase):
    def setUp(self):
        self.p = Project(GO)
        self.f = 'shop/prices_test.go'
        out = self.p.lock('shop')
        self.assertIn('locked 2 tests', out)

    def tearDown(self):
        self.p.cleanup()

    def check(self, expected):
        code, out = self.p.check()
        self.assertEqual(code, expected, out)
        return out

    def test_rename_and_subtest_name_pass(self):
        self.p.replace(self.f, 'TestReceipt', 'TestReceiptText')
        self.p.replace(self.f, 't.Run("day "', 't.Run("on "')
        self.check(0)

    def test_production_file_ignored(self):
        self.p.replace('shop/prices.go', '10', '20')
        self.check(0)

    def test_table_value_fails(self):
        self.p.replace(self.f, '{"fri", 5850}', '{"fri", 5800}')
        out = self.check(1)
        self.assertIn('TestFridayDiscount', out)

    def test_skip_fails(self):
        self.p.replace(self.f, 'func TestReceipt(t *testing.T) {\n', 'func TestReceipt(t *testing.T) {\n    t.Skip("later")\n')
        self.check(1)


class ShowAndErrors(unittest.TestCase):
    def test_show_lists_values(self):
        p = Project(PYTHON)
        try:
            code, out = p.run('show', '--tests', 'tests')
            self.assertEqual(code, 0, out)
            self.assertIn('test_friday_discount', out)
            self.assertIn('5850', out)
        finally:
            p.cleanup()

    def test_missing_lock_is_a_usage_error(self):
        p = Project(PYTHON)
        try:
            code, out = p.run('check', '--lock', 'nope.lock')
            self.assertNotEqual(code, 0)
            self.assertIn('no lock file', out)
        finally:
            p.cleanup()

    def test_lock_file_must_be_a_lock_inside_the_project(self):
        p = Project(PYTHON)
        try:
            code, out = p.run('lock', '--tests', 'tests', '--lock', 'values.txt')
            self.assertEqual(code, 1, out)
            self.assertIn('must end with .lock', out)
            code, out = p.run('lock', '--tests', 'tests', '--lock', '../outside.lock')
            self.assertEqual(code, 1, out)
            self.assertIn('inside the project folder', out)
            p.write('notes.lock', 'my own notes\n')
            code, out = p.run('lock', '--tests', 'tests', '--lock', 'notes.lock')
            self.assertEqual(code, 1, out)
            self.assertIn('not overwriting', out)
            self.assertEqual(p.read('notes.lock'), 'my own notes\n')
            code, out = p.run('lock', '--tests', 'tests', '--lock', 'untangle/values.lock')
            self.assertEqual(code, 0, out)
            code, out = p.run('lock', '--tests', 'tests', '--lock', 'untangle/values.lock')
            self.assertEqual(code, 0, out)          # renewing an existing lock is fine
        finally:
            p.cleanup()

    def test_python_syntax_error_blocks_lock(self):
        p = Project({'tests/test_bad.py': 'def test_x(:\n    pass\n'})
        try:
            code, out = p.run('lock', '--tests', 'tests', '--lock', 'v.lock')
            self.assertEqual(code, 2, out)
            self.assertIn('cannot parse', out)
        finally:
            p.cleanup()


if __name__ == '__main__':
    unittest.main()
