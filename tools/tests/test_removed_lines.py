"""Tests for removed_lines.py. Run from the repo root: python3 -m unittest discover -s tools/tests -v"""

import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SCRIPT = os.path.join(REPO, 'refactor-in-stages', 'scripts', 'removed_lines.py')

ORDER_SERVICE = '''
    package shop;

    public class OrderService {
        public String printReceipt(Order order) {
            long total = prices.totalFor(order.items());   // recomputed with the print day
            return "Total: " + Money.format(total);
        }
    }
'''


class RemovedLinesTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='rl-')
        self.git('init', '-q')
        self.git('config', 'user.email', 'test@example.com')
        self.git('config', 'user.name', 'test')
        self.write('src/main/java/shop/OrderService.java', ORDER_SERVICE)
        self.write('src/test/java/shop/OrderServiceTest.java', '''
            class OrderServiceTest {
                @Test void receipt() { assertEquals("Total: EGP 58.50", service.printReceipt(order)); }
            }
        ''')
        self.git('add', '-A')
        self.git('commit', '-q', '-m', 'start')

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def git(self, *args):
        subprocess.run(['git'] + list(args), cwd=self.root, check=True,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def write(self, path, text):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, 'w', encoding='utf-8') as fh:
            fh.write(textwrap.dedent(text).lstrip('\n'))

    def run_script(self, *args):
        proc = subprocess.run([sys.executable, SCRIPT] + list(args), cwd=self.root,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        return proc.stdout

    def test_pure_move_has_nothing_to_account_for(self):
        self.write('src/main/java/shop/OrderService.java', '''
            package shop;

            public class OrderService {
                public String printReceipt(Order order) { return receipts.print(order); }
            }
        ''')
        self.write('src/main/java/shop/ReceiptPrinter.java', '''
            package shop;

            class ReceiptPrinter {
                String print(Order order) {
                    long total = prices.totalFor(order.items());
                    return "Total: " + Money.format(total);
                }
            }
        ''')
        out = self.run_script()
        self.assertIn('Nothing to account for', out)

    def test_dropped_computation_is_listed(self):
        self.write('src/main/java/shop/OrderService.java', ORDER_SERVICE.replace(
            'long total = prices.totalFor(order.items());   // recomputed with the print day',
            'long total = order.totalCents();'))
        out = self.run_script()
        self.assertIn('Code lines that now exist nowhere (1)', out)
        self.assertIn('long total = prices.totalFor(order.items());', out)
        self.assertIn('OrderService.java', out)

    def test_removed_assertion_is_listed_under_tests(self):
        self.write('src/test/java/shop/OrderServiceTest.java', '''
            class OrderServiceTest {
                @Test void receipt() { assertNotNull(service.printReceipt(order)); }
            }
        ''')
        out = self.run_script()
        self.assertIn('Test lines that now exist nowhere (1)', out)
        self.assertIn('assertEquals("Total: EGP 58.50"', out)

    def test_committed_stage_with_two_revisions(self):
        self.write('src/main/java/shop/OrderService.java', ORDER_SERVICE.replace(
            'long total = prices.totalFor(order.items());   // recomputed with the print day',
            'long total = order.totalCents();'))
        self.git('commit', '-q', '-am', 'stage 2')
        out = self.run_script('HEAD~1', 'HEAD')
        self.assertIn('HEAD~1..HEAD', out)
        self.assertIn('long total = prices.totalFor(order.items());', out)

    def test_revisions_cannot_become_git_options(self):
        proc = subprocess.run([sys.executable, SCRIPT, '--output=hacked.txt'], cwd=self.root,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn('is not a commit', proc.stdout)
        self.assertFalse(os.path.exists(os.path.join(self.root, 'hacked.txt')))
        proc = subprocess.run([sys.executable, SCRIPT, 'no-such-branch'], cwd=self.root,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        self.assertNotEqual(proc.returncode, 0)

    def test_imports_and_braces_are_ignored(self):
        self.write('src/main/java/shop/OrderService.java', ORDER_SERVICE.replace('package shop;\n', 'package shop.orders;\n'))
        out = self.run_script()
        self.assertIn('Nothing to account for', out)


if __name__ == '__main__':
    unittest.main()
