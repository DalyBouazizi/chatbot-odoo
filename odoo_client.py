import xmlrpc.client
import logging

class OdooClient:
    def __init__(self, url, db, username, password):
        self.url = url
        self.db = db
        self.username = username
        self.password = password
        self.common = xmlrpc.client.ServerProxy('{}/xmlrpc/2/common'.format(self.url))
        self.models = xmlrpc.client.ServerProxy('{}/xmlrpc/2/object'.format(self.url))
        self.uid = None

    def authenticate(self):
        try:
            self.uid = self.common.authenticate(self.db, self.username, self.password, {})
            if self.uid:
                logging.info(f"Authenticated successfully with UID: {self.uid}")
                return True
            else:
                logging.error("Authentication failed.")
                return False
        except Exception as e:
            logging.error(f"Connection error: {e}")
            return False

    def execute_kw(self, model, method, args, kwargs=None):
        if not self.uid:
            if not self.authenticate():
                raise ConnectionError("Could not authenticate with Odoo")
        if kwargs is None:
            kwargs = {}
        return self.models.execute_kw(self.db, self.uid, self.password, model, method, args, kwargs)

    def get_products(self, limit=20):
        """Fetch list of products"""
        return self.execute_kw('product.product', 'search_read', 
                             [[['type', 'in', ['product', 'consu']]]], 
                             {'fields': ['name', 'list_price', 'qty_available', 'uom_id'], 'limit': limit})

    def get_manufacturing_orders(self, limit=10):
        """Fetch recent manufacturing orders"""
        return self.execute_kw('mrp.production', 'search_read', 
                             [], 
                             {'fields': ['name', 'product_id', 'state', 'qty_producing', 'date_start'], 
                              'limit': limit, 
                              'order': 'date_start desc'})
    
    def get_stock_by_name(self, name_part):
        """Search for products and return their stock levels"""
        return self.execute_kw('product.product', 'search_read', 
                             [[['name', 'ilike', name_part]]], 
                             {'fields': ['name', 'qty_available', 'uom_id']})
