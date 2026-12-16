import socket

import pytest


def test_connecting_to_the_internet_fails():
    # 192.0.2.1 היא כתובת ששמורה לדוגמאות, ואין מאחוריה שרת.
    with pytest.raises(RuntimeError, match="אינטרנט"):
        socket.create_connection(("192.0.2.1", 80), timeout=1)
