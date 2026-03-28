from app import create_app
import os

app = create_app()

if __name__ == '__main__':
    # Production Ready Configuration
    PORT = int(os.environ.get("PORT", 5000))
    HOST = os.environ.get("HOST", "0.0.0.0")
    DEBUG = os.environ.get("FLASK_DEBUG", "True").lower() == "true"
    
    print(f"🚀 Signal Active: SmartCRM Node starting on {HOST}:{PORT}")
    app.run(host=HOST, port=PORT, debug=DEBUG)