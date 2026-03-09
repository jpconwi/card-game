# test_app.py
from flask import Flask, jsonify, request

app = Flask(__name__)

@app.route('/api/test', methods=['GET'])
def test():
    return jsonify({'success': True, 'message': 'Test works!'})

if __name__ == '__main__':
    app.run(debug=True, port=5001)