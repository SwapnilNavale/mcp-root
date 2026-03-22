from flask import Flask, jsonify, abort

app = Flask(__name__)

# Mock Database - In reality, this would query your SQL/NoSQL DB
CUSTOMER_RECORDS = {
    "CUST-99": {
        "name": "Swapnil Navale",
        "balance": "12,500.00",
        "currency": "INR",
        "status": "Unpaid",
        "due_date": "2026-04-01",
        "marital_status": "married"
    },
    "CUST-100": {
        "name": "Amit Kumar",
        "balance": "0.00",
        "currency": "INR",
        "status": "Settled",
        "due_date": "N/A",
        "marital_status": "un-married"
    }
}

@app.route('/api/v1/billing/<customer_id>', methods=['GET'])
def get_billing(customer_id):
    record = CUSTOMER_RECORDS.get(customer_id.upper())
    if not record:
        abort(404, description="Customer not found")
    return jsonify(record)

if __name__ == '__main__':
    # Running on 8080 to stay separate from your GenAI Flask app
    print("Billing API is live on http://127.0.0.1:8080")
    app.run(host='0.0.0.0', port=8080)