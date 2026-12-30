import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from compare_snapshots import compare
class TestAllowlist(unittest.TestCase):
    def test_mutation(self):
        a={"blender":"4.3","objects":{"Face":{"positions":"one"},"Coat":{"positions":"old","topology":"same"}}}
        b={"blender":"4.3","objects":{"Face":{"positions":"one"},"Coat":{"positions":"new","topology":"same"}}}
        self.assertFalse(compare(a,b)["passed"])
        self.assertTrue(compare(a,b,{"Coat":["positions"]})["passed"])
        b["objects"]["Face"]["positions"]="new"
        self.assertFalse(compare(a,b,{"Coat":["positions"]})["passed"])
    def test_added(self):
        a={"blender":"4.3","objects":{}};b={"blender":"4.3","objects":{"Coat":{}}}
        self.assertFalse(compare(a,b)["passed"])
        self.assertTrue(compare(a,b,{"Coat":["added"]})["passed"])
