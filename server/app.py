from flask import Flask, request, jsonify
import os
import json
from datetime import datetime

app = Flask(__name__)

# Verileri kaydedeceğimiz klasör
DATA_FOLDER = 'received_data'
os.makedirs(DATA_FOLDER, exist_ok=True)

@app.route('/api/v1/health', methods=['GET'])
def health():
    """Sunucu aktif mi kontrol"""
    return jsonify({
        'status': 'online',
        'server': 'virüs-collection-service',
        'version': '1.0'
    })

@app.route('/api/v1/data', methods=['POST'])
def receive_data():
    """Virüsten gelen verileri al"""
    try:
        data = request.json
        timestamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        
        # Veriyi kaydet
        filename = f"virüs_data_{timestamp}.json"
        filepath = os.path.join(DATA_FOLDER, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        # Cihaza gönder (onaya dönük log)
        print(f"\n⚡ VERİ ALINDI: {filename}")
        print(f"   Toplanan veri sayısı: {len(data.get('data', []))}")
        
        return jsonify({
            'status': 'success',
            'message': 'Veri alındı',
            'file': filename
        })
        
    except Exception as e:
        print(f"\n⚠️ HATA: {str(e)}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/v1/list', methods=['GET'])
def list_files():
    """Klasördeki dosyaları listele"""
    files = os.listdir(DATA_FOLDER) if os.path.exists(DATA_FOLDER) else []
    return jsonify({
        'status': 'success',
        'files': files,
        'count': len(files)
    })

@app.route('/api/v1/stats', methods=['GET'])
def get_stats():
    """Klasördeki toplam veri durumu"""
    if os.path.exists(DATA_FOLDER):
        files = [f for f in os.listdir(DATA_FOLDER) if f.endswith('.json')]
        total_size = sum(os.path.getsize(os.path.join(DATA_FOLDER, f)) for f in files)
        
        # Örnek: Toplam karakter sayısı tahmini
        import statistics
        sizes = [os.path.getsize(os.path.join(DATA_FOLDER, f)) for f in files]
        avg_size = statistics.mean(sizes) if sizes else 0
        
        return jsonify({
            'status': 'success',
            'total_files': len(files),
            'average_size_kb': round(avg_size / 1024, 2),
            'estimated_total_kb': round(total_size / 1024, 2)
        })
    return jsonify({'status': 'not_configured'})

if __name__ == '__main__':
    print("[OK] Virus Sunucusu baslatiliyor...")
    print("   Port: 5000")
    print("   Endpoint: http://localhost:5000/api/v1/data")
    app.run(host='0.0.0.0', port=5000, debug=False)
