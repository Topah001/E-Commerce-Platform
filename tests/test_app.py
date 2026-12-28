import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import app,base
class Tests(unittest.TestCase):
 def setUp(self):base.DB=Path(__file__).resolve().parents[1]/'data'/'test.sqlite3';base.DB.parent.mkdir(exist_ok=True);base.DB.unlink(missing_ok=True);app.init_db();self.u=base.register_user('buyer','sample-pass-123')
 def tearDown(self):base.DB.unlink(missing_ok=True)
 def test_checkout_price_and_items(self):
  o=app.checkout(self.u['id'],[{'id':1,'quantity':2}]);self.assertEqual(o['total'],2598)
  with base.connect() as c:self.assertEqual(c.execute('SELECT quantity FROM order_items').fetchone()[0],2)
 def test_unknown_product_and_quantity_rejected(self):
  with self.assertRaises(ValueError):app.checkout(self.u['id'],[{'id':999,'quantity':1}])
  with self.assertRaises(ValueError):app.checkout(self.u['id'],[{'id':1,'quantity':100}])
  with self.assertRaises(ValueError):app.checkout(self.u['id'],[{'id':1,'quantity':20},{'id':1,'quantity':1}])
 def test_multi_item_order_total(self):self.assertEqual(app.checkout(self.u['id'],[{'id':1,'quantity':1},{'id':2,'quantity':1}])['total'],3798)
 def test_forms_do_not_use_current_target_after_await(self):
  js=(Path(__file__).resolve().parents[1]/'app.js').read_text(encoding='utf-8');self.assertNotIn('e.currentTarget.reset',js);self.assertNotIn('e.currentTarget.hidden',js)
if __name__=='__main__':unittest.main()


