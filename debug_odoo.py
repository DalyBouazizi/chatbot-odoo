
import xmlrpc.client
import traceback
import sys

# Configuration from app.py
ODOO_URL = "https://notebookcraft.odoo.com"
DB = "notebookcraft"
USERNAME = "bouazizimedali50@gmaim.com"
PASSWORD = "26fbf20b504cbc9db0191e127210aca3bea96d74"

def test_connection():
    print(f"Testing connection to: {ODOO_URL}")
    print(f"Database: {DB}")
    print(f"Username: {USERNAME}")
    
    try:
        common = xmlrpc.client.ServerProxy('{}/xmlrpc/2/common'.format(ODOO_URL))
        print("Contacting Odoo server...")
        version = common.version()
        print(f"Server version: {version}")
        
        print("Authenticating...")
        uid = common.authenticate(DB, USERNAME, PASSWORD, {})
        
        if uid:
            print(f"SUCCESS! Authenticated with UID: {uid}")
            return True
        else:
            print("FAILURE: Authentication returned False (invalid credentials?)")
            return False
            
    except Exception:
        print("\nERROR OCCURRED:")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_connection()
