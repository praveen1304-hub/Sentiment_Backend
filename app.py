from flask import Flask, request, jsonify
from flask_cors import CORS
from scraper import scrape_data
from database import get_cached_analysis, save_analysis

app = Flask(__name__)
CORS(app) # Connects Frontend to Backend

@app.route('/api/analyze', methods=['POST'])
def analyze():
    url = request.json.get('productUrl')
    
    if not url:
        return jsonify({"error": "No URL provided"}), 400

    # Step 1: Check if we have this in our MongoDB (Cache)
    cached_data = get_cached_analysis(url)
    if cached_data:
        cached_data.pop('_id', None) # Remove MongoDB specific ID
        return jsonify({**cached_data, "source": "Database Cache"})

    # Step 2: If not in DB, start the Scraper
    try:
        scraped_result = scrape_data(url)
        
        # Step 3: Save to MongoDB for future use
        save_analysis(url, scraped_result)
        
        return jsonify({**scraped_result, "source": "Fresh Neural Scan"})
    except Exception as e:
        print(f"Server Error: {str(e)}")
        return jsonify({"error": "Bypass failed. Check URL or Network."}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)