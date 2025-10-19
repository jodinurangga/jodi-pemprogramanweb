from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from pymongo import MongoClient
from datetime import datetime
import os
import uuid

app = Flask(__name__)
app.secret_key = 'dev-secret-key-change-in-production-12345'

# MongoDB Configuration
MONGO_URI = 'mongodb+srv://yokoamba:jodi@cluster0.mitlw.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0'
DATABASE_NAME = 'land_preorder_db'

## Minimal in-memory fallback collection used when MongoDB is not available.
class InMemoryCollection:
    def __init__(self, docs=None):
        self.docs = list(docs or [])

    def count_documents(self, filter=None):
        if not filter:
            return len(self.docs)
        return sum(1 for d in self.docs if all(d.get(k) == v for k, v in filter.items()))

    def insert_many(self, documents):
        self.docs.extend(documents)

    def insert_one(self, document):
        self.docs.append(document)
        class R:
            def __init__(self, _id):
                self.inserted_id = _id
        return R(document.get('id', True))

    def find(self, filter=None):
        class Cursor:
            def __init__(self, docs):
                self._docs = list(docs)

            def sort(self, key, direction=-1):
                reverse = direction == -1
                self._docs.sort(key=lambda d: d.get(key), reverse=reverse)
                return self

            def __iter__(self):
                return iter(self._docs)

        if not filter:
            return Cursor(self.docs)
        results = [d for d in self.docs if all(d.get(k) == v for k, v in (filter or {}).items())]
        return Cursor(results)

    def find_one(self, filter=None):
        for d in self.docs:
            if not filter or all(d.get(k) == v for k, v in filter.items()):
                return d
        return None

    def update_one(self, filter, update):
        for d in self.docs:
            if all(d.get(k) == v for k, v in filter.items()):
                if isinstance(update, dict) and '$set' in update:
                    for k, v in update['$set'].items():
                        d[k] = v
                return

    def delete_one(self, filter):
        for i, d in enumerate(self.docs):
            if all(d.get(k) == v for k, v in filter.items()):
                del self.docs[i]
                return


# Initialize fallback collections so code won't crash if Mongo fails
lands_collection = InMemoryCollection([])
orders_collection = InMemoryCollection([])

# MongoDB Connection
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    client.server_info()
    db = client[DATABASE_NAME]
    lands_collection = db['lands']
    orders_collection = db['orders']
    print("✅ Connected to MongoDB successfully!")
except Exception as e:
    print(f"❌ MongoDB connection error: {e}")
    print("⚠️ Make sure MongoDB is running on localhost:27017")

def generate_id():
    """Generate unique ID using UUID"""
    return str(uuid.uuid4())

def init_sample_data():
    """Initialize database with sample land data"""
    try:
        if lands_collection.count_documents({}) == 0:
            sample_lands = [
                {
                    'id': generate_id(),
                    'nama': 'Tanah Kavling Sunset View',
                    'lokasi': 'Jl. Merdeka No. 45, Bandung',
                    'luas': 200,
                    'harga': 'Rp 500.000.000',
                    'status': 'Tersedia'
                },
                {
                    'id': generate_id(),
                    'nama': 'Tanah Investasi Strategis',
                    'lokasi': 'Jl. Sudirman No. 12, Jakarta',
                    'luas': 350,
                    'harga': 'Rp 1.200.000.000',
                    'status': 'Tersedia'
                },
                {
                    'id': generate_id(),
                    'nama': 'Tanah Perumahan Elite',
                    'lokasi': 'Jl. Gatot Subroto No. 88, Surabaya',
                    'luas': 150,
                    'harga': 'Rp 400.000.000',
                    'status': 'Sudah Dipesan'
                },
                {
                    'id': generate_id(),
                    'nama': 'Tanah Kavling Premium',
                    'lokasi': 'Jl. Ahmad Yani No. 23, Yogyakarta',
                    'luas': 250,
                    'harga': 'Rp 650.000.000',
                    'status': 'Tersedia'
                },
                {
                    'id': generate_id(),
                    'nama': 'Tanah Komersial Dekat Mall',
                    'lokasi': 'Jl. Diponegoro No. 67, Semarang',
                    'luas': 300,
                    'harga': 'Rp 850.000.000',
                    'status': 'Tersedia'
                },
                {
                    'id': generate_id(),
                    'nama': 'Tanah View Gunung Premium',
                    'lokasi': 'Jl. Raya Puncak No. 100, Bogor',
                    'luas': 400,
                    'harga': 'Rp 1.500.000.000',
                    'status': 'Tersedia'
                },
                {
                    'id': generate_id(),
                    'nama': 'Tanah Pinggir Jalan Raya',
                    'lokasi': 'Jl. Protokol No. 55, Medan',
                    'luas': 180,
                    'harga': 'Rp 550.000.000',
                    'status': 'Tersedia'
                }
            ]
            lands_collection.insert_many(sample_lands)
            print(f"✅ Inserted {len(sample_lands)} sample lands into database")
        else:
            print(f"ℹ️ Database already has {lands_collection.count_documents({})} lands")
    except Exception as e:
        print(f"❌ Error initializing sample data: {e}")

@app.route('/')
def index():
    """Home page - Display list of available lands"""
    try:
        lands = list(lands_collection.find())
        return render_template('index.html', lands=lands)
    except Exception as e:
        flash(f'Terjadi kesalahan saat mengambil data: {str(e)}', 'error')
        return render_template('index.html', lands=[])

@app.route('/preorder/<land_id>')
def preorder(land_id):
    """Pre-order form page for specific land"""
    try:
        if not land_id or len(land_id) < 10:
            flash('ID tanah tidak valid!', 'error')
            return redirect(url_for('index'))
        
        land = lands_collection.find_one({'id': land_id})
        
        if not land:
            flash('Tanah tidak ditemukan!', 'error')
            return redirect(url_for('index'))
        
        if land['status'] == 'Sudah Dipesan':
            flash('Maaf, tanah ini sudah dipesan oleh orang lain!', 'warning')
            return redirect(url_for('index'))
        
        return render_template('preorder.html', land=land)
    
    except Exception as e:
        flash(f'Terjadi kesalahan: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/submit_order', methods=['POST'])
def submit_order():
    """Submit pre-order form"""
    try:
        land_id = request.form.get('land_id')
        
        required_fields = ['land_id', 'nama_tanah', 'nama_lengkap', 'nomor_hp', 'email', 'alamat']
        for field in required_fields:
            if not request.form.get(field):
                flash(f'Field {field} wajib diisi!', 'error')
                return redirect(url_for('preorder', land_id=land_id))
        
        if not land_id or len(land_id) < 10:
            flash('ID tanah tidak valid!', 'error')
            return redirect(url_for('index'))
        
        land = lands_collection.find_one({'id': land_id})
        if not land:
            flash('Tanah tidak ditemukan!', 'error')
            return redirect(url_for('index'))
        
        if land['status'] == 'Sudah Dipesan':
            flash('Maaf, tanah ini sudah dipesan!', 'warning')
            return redirect(url_for('index'))
        
        order_data = {
            'id': generate_id(),
            'land_id': land_id,
            'nama_tanah': request.form.get('nama_tanah'),
            'nama_lengkap': request.form.get('nama_lengkap').strip(),
            'nomor_hp': request.form.get('nomor_hp').strip(),
            'email': request.form.get('email').strip().lower(),
            'alamat': request.form.get('alamat').strip(),
            'catatan': request.form.get('catatan', '').strip(),
            'tanggal_pesan': datetime.now(),
            'status_pesanan': 'Pending'
        }
        
        result = orders_collection.insert_one(order_data)
        
        if result.inserted_id:
            lands_collection.update_one(
                {'id': land_id},
                {'$set': {'status': 'Sudah Dipesan'}}
            )
            
            flash(f'✅ Pre-order berhasil! Terima kasih {order_data["nama_lengkap"]}, kami akan segera menghubungi Anda.', 'success')
        else:
            flash('Gagal menyimpan pesanan, silakan coba lagi!', 'error')
        
        return redirect(url_for('index'))
    
    except Exception as e:
        flash(f'Terjadi kesalahan: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/admin/orders')
def admin_orders():
    """Admin page - Display all orders"""
    try:
        orders = list(orders_collection.find().sort('tanggal_pesan', -1))
        return render_template('admin_orders.html', orders=orders)
    except Exception as e:
        flash(f'Terjadi kesalahan saat mengambil data pesanan: {str(e)}', 'error')
        return render_template('admin_orders.html', orders=[])


def _serialize_doc(doc):
    """Convert non-JSON-serializable fields to JSON-friendly types."""
    if not doc:
        return None
    out = {}
    for k, v in doc.items():
        if isinstance(v, datetime):
            out[k] = v.isoformat()
        else:
            out[k] = v
    return out


"""
JSON API endpoints for external frontend (Next.js)
"""
@app.route('/api/lands', methods=['GET'])
def api_lands():
    try:
        lands = list(lands_collection.find())
        return jsonify([_serialize_doc(l) for l in lands]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/lands/<land_id>', methods=['GET'])
def api_land(land_id):
    try:
        land = lands_collection.find_one({'id': land_id})
        if not land:
            return jsonify({'error': 'Not found'}), 404
        return jsonify(_serialize_doc(land)), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/orders', methods=['GET', 'POST'])
def api_orders():
    try:
        if request.method == 'GET':
            orders = list(orders_collection.find().sort('tanggal_pesan', -1))
            return jsonify([_serialize_doc(o) for o in orders]), 200

        # POST: create a new order (similar to submit_order but JSON)
        data = request.get_json() or {}
        required_fields = ['land_id', 'nama_tanah', 'nama_lengkap', 'nomor_hp', 'email', 'alamat']
        for f in required_fields:
            if not data.get(f):
                return jsonify({'error': f'Field {f} wajib diisi!'}), 400

        land = lands_collection.find_one({'id': data.get('land_id')})
        if not land:
            return jsonify({'error': 'Tanah tidak ditemukan!'}), 404
        if land.get('status') == 'Sudah Dipesan':
            return jsonify({'error': 'Tanah sudah dipesan!'}), 409

        order_data = {
            'id': generate_id(),
            'land_id': data.get('land_id'),
            'nama_tanah': data.get('nama_tanah'),
            'nama_lengkap': data.get('nama_lengkap').strip(),
            'nomor_hp': data.get('nomor_hp').strip(),
            'email': data.get('email').strip().lower(),
            'alamat': data.get('alamat').strip(),
            'catatan': data.get('catatan', '').strip(),
            'tanggal_pesan': datetime.now(),
            'status_pesanan': 'Pending'
        }

        res = orders_collection.insert_one(order_data)
        if res.inserted_id:
            lands_collection.update_one({'id': data.get('land_id')}, {'$set': {'status': 'Sudah Dipesan'}})
            return jsonify({'ok': True, 'order': _serialize_doc(order_data)}), 201
        else:
            return jsonify({'error': 'Gagal menyimpan pesanan'}), 500

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/orders/<order_id>', methods=['DELETE'])
def api_delete_order(order_id):
    try:
        order = orders_collection.find_one({'id': order_id})
        if not order:
            return jsonify({'error': 'Pesanan tidak ditemukan'}), 404

        lands_collection.update_one({'id': order['land_id']}, {'$set': {'status': 'Tersedia'}})
        orders_collection.delete_one({'id': order_id})
        return jsonify({'ok': True}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/admin/delete_order/<order_id>', methods=['POST'])
def delete_order(order_id):
    """Delete order and restore land status"""
    try:
        if not order_id or len(order_id) < 10:
            flash('ID pesanan tidak valid!', 'error')
            return redirect(url_for('admin_orders'))
        
        order = orders_collection.find_one({'id': order_id})
        if order:
            lands_collection.update_one(
                {'id': order['land_id']},
                {'$set': {'status': 'Tersedia'}}
            )
            
            orders_collection.delete_one({'id': order_id})
            flash('✅ Pesanan berhasil dihapus dan status tanah dikembalikan!', 'success')
        else:
            flash('Pesanan tidak ditemukan!', 'error')
        
        return redirect(url_for('admin_orders'))
    
    except Exception as e:
        flash(f'Terjadi kesalahan: {str(e)}', 'error')
        return redirect(url_for('admin_orders'))

@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors"""
    flash('Halaman tidak ditemukan!', 'error')
    return redirect(url_for('index'))

@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors"""
    flash('Terjadi kesalahan server, silakan coba lagi!', 'error')
    return redirect(url_for('index'))

@app.route('/health')
def health_check():
    """Health check endpoint"""
    try:
        client.server_info()
        return {
            'status': 'healthy',
            'database': 'connected',
            'lands_count': lands_collection.count_documents({}),
            'orders_count': orders_collection.count_documents({})
        }, 200
    except Exception as e:
        return {
            'status': 'unhealthy',
            'error': str(e)
        }, 500

if __name__ == '__main__':
    # Initialize sample data regardless of MongoDB connection status
    init_sample_data()
    # Start the Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)