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
        # 1. OpenStreetMap API से किसी भी छोटे गांव, शहर या पिनकोड की लोकेशन निकालना
        nom_domain = "nominatim." + "openstreetmap.org"
        geo_url = f"https://{nom_domain}/search?q={place}, India&format=json&limit=1"
        headers = {"User-Agent": "StudentWeatherApp/1.0"}
        
        geo_res = requests.get(geo_url, headers=headers, timeout=10).json()
        
        if not geo_res:
            return jsonify({"error": "यह गांव या शहर नहीं मिला! कृपया सही स्पेलिंग या पिनकोड डालें।"}), 404
            
        lat = geo_res[0]["lat"]
        lon = geo_res[0]["lon"]
        # पूरा नाम (गांव + जिला/राज्य) निकालना
        display_name = geo_res[0]["display_name"].split(",")[0]

        # 2. उस लोकेशन का लाइव मौसम निकालना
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
        return jsonify({"error": "इंटरनेट या सर्वर में समस्या है, कृपया फिर से प्रयास करें।"}), 500

if __name__ == "__main__":
    app.run(debug=True)