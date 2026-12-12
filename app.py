from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/get_weather", methods=["POST"])
def get_weather():
    user_data = request.get_json()
    place = user_data.get("city", "").strip()
    
    if not place:
        return jsonify({"error": "कृपया गांव, शहर या पिनकोड लिखें!"}), 400

    try:
        # Open-Meteo की तेज़ सर्च API (यह Render सर्वर पर कभी ब्लॉक नहीं होती)
        geo_domain = "geocoding-api." + "open-meteo.com"
        geo_url = f"https://{geo_domain}/v1/search?name={place}&count=5&language=en&format=json"
        geo_res = requests.get(geo_url, timeout=10).json()
        
        if "results" not in geo_res:
            return jsonify({"error": "यह जगह नहीं मिली! कृपया सही स्पेलिंग या पास के कस्बे का नाम डालें।"}), 404
            
        # भारत (India) की लोकेशन को प्राथमिकता देना
        selected = geo_res["results"][0]
        for item in geo_res["results"]:
            if item.get("country_code") == "IN":
                selected = item
                break
                
        lat = selected["latitude"]
        lon = selected["longitude"]
        display_name = f"{selected['name']}, {selected.get('admin1', '')}"

        # लाइव मौसम निकालना
        weather_domain = "api." + "open-meteo.com"
        weather_url = f"https://{weather_domain}/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
        w_res = requests.get(weather_url, timeout=10).json()
        
        current = w_res["current"]
        result = {
            "city": display_name,
            "temp": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"],
            "condition": f"हवा की गति: {current['wind_speed_10m']} km/h"
        }
        return jsonify(result)
        
    except Exception as e:
        print("Error:", e)
        return jsonify({"error": "सर्वर व्यस्त है, कृपया 2 सेकंड बाद फिर से प्रयास करें।"}), 500

if __name__ == "__main__":
    app.run(debug=True)
