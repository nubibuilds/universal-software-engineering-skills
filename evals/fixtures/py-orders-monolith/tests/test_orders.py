from unittest import mock

from shop.orders import service


def test_total_is_sum_of_lines():
    with mock.patch.object(service, "sqlite3") as sq, \
         mock.patch.object(service, "create_invoice"), mock.patch.object(service, "send_email"):
        sq.connect.return_value.execute.return_value.lastrowid = 7
        assert service.place_order("a@example.com", [("A", 2, 150), ("B", 1, 200)]) == 7
        args = sq.connect.return_value.execute.call_args[0][1]
        assert args[1] == 500
