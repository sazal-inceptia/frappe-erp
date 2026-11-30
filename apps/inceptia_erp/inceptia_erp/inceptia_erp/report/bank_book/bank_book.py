from inceptia_erp.inceptia_erp.report.book_utils import execute_account_book


def execute(filters=None):
	return execute_account_book(filters, "Bank")
