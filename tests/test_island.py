import importlib.util, json, pathlib, unittest
R=pathlib.Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_loader("iphone",loader=None)
# Load server module without running main (it has no .py suffix)
import importlib.machinery
loader=importlib.machinery.SourceFileLoader("iphone",str(R/"bin/island-iphone-server"))
spec=importlib.util.spec_from_loader("iphone",loader); mod=importlib.util.module_from_spec(spec); loader.exec_module(mod)
class T(unittest.TestCase):
    def test_validate_battery(self): self.assertEqual(mod.validate({"battery":82,"name":"iPhone"})["battery"],82)
    def test_validate_rejects_range(self):
        with self.assertRaises(ValueError): mod.validate({"battery":101})
    def test_validate_sanitises(self): self.assertNotIn("|",mod.validate({"message":"a|b\nc"})["message"])
    def test_themes_valid(self):
        for f in (R/"themes").glob("*.json"): json.loads(f.read_text())
    def test_version(self): self.assertEqual((R/"VERSION").read_text().strip(),"2.5.0")
if __name__=="__main__": unittest.main()
