import re
import tempfile
import unittest
from datetime import date
from pathlib import Path

from code.exporter.html import HtmlExporter
from code.model.account import Account, OwnerAccount
from code.model.configuration import Configuration
from code.model.log import Log
from code.model.transaction import Transaction
from code.model.transactions_wrapper import TransactionsWrapper

SENDER = "<script>x</script> Tom & Jerry with a long name"


class TestHtmlExporter(unittest.TestCase):
    def export(self, from_date, to_date):
        with tempfile.TemporaryDirectory() as folder:
            settings = Path(folder, "settings.yml")
            settings.write_text("{}", encoding="utf-8")
            configuration = Configuration(
                str(settings), [], folder, ["html"], False, True, False, False, False, False,
                from_date=from_date, to_date=to_date,
            )
            log = Log(configuration)
            transaction = Transaction(
                log, "/docs/statement.pdf", Account(log, name=SENDER), OwnerAccount(log, id="DE00", institute="Bank")
            )
            transaction.setValue(10)
            transaction.currency = "EUR"
            transaction.setTransactionDate("2026-02-01")
            transaction.description = "Invoice"
            transaction.setTransactionId()
            page = Path(folder, "page.html")
            HtmlExporter(TransactionsWrapper(log, [transaction]), configuration, log, str(page)).export()
            return page.read_text(encoding="utf-8")

    def test_the_text_of_a_transaction_is_text_in_the_page(self):
        page = self.export(None, None)
        self.assertIn("&lt;script&gt;x&lt;/script&gt; Tom &amp; Jerry", page)
        self.assertNotIn("<script>x</script>", page)

    def test_the_filter_line_keeps_its_line_break(self):
        for from_date, to_date, text in (
            (date(2026, 1, 1), date(2026, 12, 31), " to 2026-12-31"),
            (date(2026, 1, 1), None, "Filtered: on or after 2026-01-01"),
        ):
            with self.subTest(text=text):
                self.assertRegex(self.export(from_date, to_date), re.escape(text) + r"[^<&]*<br />Created: ")


if __name__ == "__main__":
    unittest.main()
