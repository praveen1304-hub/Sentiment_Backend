from pymongo import MongoClient
import datetime
import certifi # <--- Critical for Cloud Connection

# 1. REPLACE THIS with your actual connection string from Atlas
# Ensure you replace <db_password> with your actual database user password
MONGO_URI = "mongodb+srv://praveen077r_db_user:ZV03hOnDdU2wtuSU@cluster0.hong8xt.mongodb.net/?appName=Cluster0"

try:
    # Get the path to verified certificates
    ca = certifi.where()

    # Create the client with SSL certificate verification
    client = MongoClient(
        MONGO_URI, 
        tlsCAFile=ca,                      # Uses certifi for handshake
        serverSelectionTimeoutMS=5000      # Fails fast if connection is bad
    )
    
    # Select the database and collection
    db = client['voxalux_db']
    collection = db['analyses']
    
    # Test the connection (The Ping)
    client.admin.command('ping')
    print("✅ NEURAL LINK STABLE: Connected to MongoDB Atlas Cloud.")

except Exception as e:
    print(f"❌ CLOUD CONNECTION ERROR: {e}")
    print("💡 HINT: Check your Atlas 'Network Access' to ensure your IP is whitelisted.")
    collection = None

def get_cached_analysis(url):
    if collection is None: return None
    try:
        return collection.find_one({"url": url})
    except:
        return None

def save_analysis(url, data):
    if collection is None: return
    try:
        data['url'] = url
        data['timestamp'] = datetime.datetime.utcnow()
        # Use upsert to update if exists, insert if new
        collection.update_one({"url": url}, {"$set": data}, upsert=True)
        print("💾 Analysis Synced to Atlas Cloud.")
    except Exception as e:
        print(f"⚠️ Cloud Save Failed: {e}")