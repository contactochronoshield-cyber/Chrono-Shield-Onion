import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("vigilante", Path(__file__).parents[1] / "backend" / "vigilante.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)

def test_detecta_cambio_y_borrado(tmp_path):
    f = tmp_path / "router.conf"
    f.write_text("a")
    assert v.revisar([str(f)], tmp_path) == []
    f.write_text("b")
    assert len(v.revisar([str(f)], tmp_path)) == 1
    f.unlink()
    assert v.revisar([str(f)], tmp_path)[0]["despues"] is None
