from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Mengizinkan request HTTP dari front-end

# In-memory storage (sesuai ketentuan Tugas 9: tanpa database, menggunakan List & Dict)
categories = [
    {"category_id": 1, "category_name": "Makanan", "description": "Produk makanan ringan dan roti"},
    {"category_id": 2, "category_name": "Minuman", "description": "Minuman kemasan dan seduh"}
]

products = [
    {"product_id": 1, "product_name": "Roti Coklat", "category_id": 1, "price": 5000, "stock": 50},
    {"product_id": 2, "product_name": "Kopi Susu", "category_id": 2, "price": 15000, "stock": 30}
]

transactions = [
    {"transaction_id": 1, "product_id": 1, "quantity": 2, "total_price": 10000, "transaction_date": "2026-11-17"}
]

# --- ENDPOINT DASHBOARD SUMMARY ---
@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    return jsonify({
        "total_products": len(products),
        "total_categories": len(categories),
        "total_transactions": len(transactions),
        "recent_transactions": transactions[-5:]
    }), 200

# --- CRUD CATEGORY ---
@app.route('/api/categories', methods=['GET', 'POST'])
def handle_categories():
    if request.method == 'GET':
        return jsonify(categories), 200
    data = request.json
    new_id = max([c['category_id'] for c in categories], default=0) + 1
    new_cat = {
        "category_id": new_id,
        "category_name": data['category_name'],
        "description": data.get('description', '')
    }
    categories.append(new_cat)
    return jsonify(new_cat), 201

@app.route('/api/categories/<int:cat_id>', methods=['PUT', 'DELETE'])
def modify_category(cat_id):
    cat = next((c for c in categories if c['category_id'] == cat_id), None)
    if not cat:
        return jsonify({"error": "Kategori tidak ditemukan"}), 404
    if request.method == 'DELETE':
        categories.remove(cat)
        return jsonify({"message": "Kategori dihapus"}), 200
    data = request.json
    cat['category_name'] = data.get('category_name', cat['category_name'])
    cat['description'] = data.get('description', cat['description'])
    return jsonify(cat), 200

# --- CRUD PRODUCT ---
@app.route('/api/products', methods=['GET', 'POST'])
def handle_products():
    if request.method == 'GET':
        return jsonify(products), 200
    data = request.json
    new_id = max([p['product_id'] for p in products], default=0) + 1
    new_prod = {
        "product_id": new_id,
        "product_name": data['product_name'],
        "category_id": int(data['category_id']),
        "price": int(data['price']),
        "stock": int(data['stock'])
    }
    products.append(new_prod)
    return jsonify(new_prod), 201

@app.route('/api/products/<int:prod_id>', methods=['PUT', 'DELETE'])
def modify_product(prod_id):
    prod = next((p for p in products if p['product_id'] == prod_id), None)
    if not prod:
        return jsonify({"error": "Produk tidak ditemukan"}), 404
    if request.method == 'DELETE':
        products.remove(prod)
        return jsonify({"message": "Produk dihapus"}), 200
    data = request.json
    prod['product_name'] = data.get('product_name', prod['product_name'])
    prod['category_id'] = int(data.get('category_id', prod['category_id']))
    prod['price'] = int(data.get('price', prod['price']))
    prod['stock'] = int(data.get('stock', prod['stock']))
    return jsonify(prod), 200

# --- CRUD TRANSACTION (Melibatkan Entitas Product & Transaction) ---
@app.route('/api/transactions', methods=['GET', 'POST'])
def handle_transactions():
    if request.method == 'GET':
        return jsonify(transactions), 200
    data = request.json
    prod_id = int(data['product_id'])
    qty = int(data['quantity'])
    
    prod = next((p for p in products if p['product_id'] == prod_id), None)
    if not prod:
        return jsonify({"error": "Produk tidak ditemukan"}), 404
    if prod['stock'] < qty:
        return jsonify({"error": "Stok produk tidak mencukupi"}), 400
    
    # Kurangi stok produk secara otomatis & hitung total harga
    prod['stock'] -= qty
    total_price = prod['price'] * qty
    new_id = max([t['transaction_id'] for t in transactions], default=0) + 1
    
    new_trx = {
        "transaction_id": new_id,
        "product_id": prod_id,
        "product_name": prod['product_name'],
        "quantity": qty,
        "total_price": total_price,
        "transaction_date": datetime.now().strftime("%Y-%m-%d")
    }
    transactions.append(new_trx)
    return jsonify(new_trx), 201

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)