import os
import sys
import threading

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lab.mini_lab import creer_serveur  # noqa: E402


@pytest.fixture(scope="session")
def url_lab():
    srv = creer_serveur(0)  # port libre choisi par l'OS
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()
