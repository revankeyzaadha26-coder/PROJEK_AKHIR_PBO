import io
from contextlib import redirect_stdout


def diam(fungsi, *args, **kwargs):
    """Menjalankan fungsi tanpa menampilkan output print ke layar."""
    with redirect_stdout(io.StringIO()):
        return fungsi(*args, **kwargs)
