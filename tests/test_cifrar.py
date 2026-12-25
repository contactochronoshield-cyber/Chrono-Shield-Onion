import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("cifrar", Path(__file__).parents[1] / "backend" / "cifrar.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)

def test_ida_y_vuelta(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "x.txt").write_bytes(b"secreto")
    c.crear_clave(tmp_path / "k")
    assert c.cifrar(tmp_path / "k", tmp_path / "a", tmp_path / "b") == 1
    c.descifrar(tmp_path / "k", tmp_path / "b" / "x.txt.chronoenc", tmp_path / "y")
    assert (tmp_path / "y").read_bytes() == b"secreto"
