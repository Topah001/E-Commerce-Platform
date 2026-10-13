from http.server import ThreadingHTTPServer
from base import APIHandler,connect,init_common,auth_user
import time
PRODUCTS=[(1,'Field Notes Notebook','Dot-grid paper, recycled cover.',1299),(2,'Everyday Bottle','Insulated stainless steel, 500 ml.',2499),(3,'Desk Plant Kit','A small pot and easy-care succulent.',1899),(4,'Canvas Tote','Sturdy cotton carry-all.',999)]
def init_db():
 init_common()
 with connect() as c:c.executescript('CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id),total INTEGER NOT NULL,created INTEGER NOT NULL); CREATE TABLE IF NOT EXISTS order_items(id INTEGER PRIMARY KEY,order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,product_id INTEGER NOT NULL,name TEXT NOT NULL,price INTEGER NOT NULL,quantity INTEGER NOT NULL);')
def checkout(uid,items):
 if not isinstance(items,list) or not items or len(items)>30:raise ValueError('Your cart is empty or too large.')
 counts={}
 for item in items:
  try:pid=int(item['id']);qty=int(item['quantity'])
  except (KeyError,TypeError,ValueError):raise ValueError('Invalid cart item.')
  if qty<1 or qty>20:raise ValueError('Quantity must be 1–20.')
  counts[pid]=counts.get(pid,0)+qty
  if counts[pid]>20:raise ValueError('Quantity must be 1–20 per product.')
 catalog={p[0]:p for p in PRODUCTS}
 if any(pid not in catalog for pid in counts):raise ValueError('Product not found.')
 total=sum(catalog[i][3]*qty for i,qty in counts.items())
 with connect() as c:
  cur=c.execute('INSERT INTO orders(user_id,total,created) VALUES(?,?,?)',(uid,total,int(time.time())));oid=cur.lastrowid
  for i,qty in counts.items():
   _,name,_,price=catalog[i];c.execute('INSERT INTO order_items(order_id,product_id,name,price,quantity) VALUES(?,?,?,?,?)',(oid,i,name,price,qty))
 return {'id':oid,'total':total}
class Handler(APIHandler):
 def api_get(self):
  u=auth_user(self)
  if self.path=='/api/catalog':self.send_json({'products':[{'id':i,'name':n,'description':d,'price':p} for i,n,d,p in PRODUCTS],'user':u});return
  if self.path=='/api/orders':
   if not u:self.send_json({'error':'Sign in to view orders.'},401);return
   with connect() as c:
    orders=[]
    for o in c.execute('SELECT id,total,created FROM orders WHERE user_id=? ORDER BY created DESC',(u['id'],)):
     x=dict(o);x['items']=[dict(i) for i in c.execute('SELECT name,price,quantity FROM order_items WHERE order_id=?',(o['id'],))];orders.append(x)
   self.send_json({'orders':orders});return
  self.send_json({'error':'Not found.'},404)
 def api_post(self,d):
  if self.path!='/api/checkout':self.send_json({'error':'Not found.'},404);return
  u=auth_user(self)
  if not u:self.send_json({'error':'Sign in before placing a demo order.'},401);return
  self.send_json({'order':checkout(u['id'],d.get('items')),'notice':'Demo only — no payment was taken.'},201)
def main():
 init_db();print('Store running at http://127.0.0.1:8000',flush=True);ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
if __name__=='__main__':main()

