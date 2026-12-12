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
        return jsonify({"error": "कृपया गांव या शहर का नाम लिखें!"}), 400

    s = chr(47)  # यह '/' (स्लैश) बनाता है ताकि URL कभी न कटे

    # तरीका 1: Open-Meteo API (गांव और शहर दोनों के लिए)
    try:
        geo_host = "https://open-meteo.com"
        g_url = f"https:{s}{s}{geo_host}{s}v1{s}search?name={place}&count=5&language=en&format=json"
        g_res = requests.get(g_url, timeout=8).json()
        
        if "results" in g_res and len(g_res["results"]) > 0:
            selected = g_res["results"][0]
            for item in g_res["results"]:
                if item.get("country_code") == "IN":
                    selected = item
                    break
                    
            lat = selected["latitude"]
            lon = selected["longitude"]
            name = f"{selected['name']}, {selected.get('admin1', '')}"
            
            w_host = "https://open-meteo.com"
            w_url = f"https:{s}{s}{w_host}{s}v1{s}forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m,wind_speed_10m"
            w_res = requests.get(w_url, timeout=8).json()
            curr = w_res["current"]
            
            return jsonify({
                "city": name,
                "temp": curr["temperature_2m"],
                "humidity": curr["relative_humidity_2m"],
                "condition": f"हवा की गति: {curr['wind_speed_10m']} km/h"
            })
    except Exception:
        pass

    # तरीका 2 (बैकअप): wttr.in API
    try:
        backup_url = f"https:{s}{s}wttr.in{s}{place}?format=j1"
        b_res = requests.get(backup_url, headers={"User-Agent": "curl/7.68.0"}, timeout=8).json()
        curr = b_res["current_condition"][0]
        
        return jsonify({
            "city": place.capitalize(),
            "temp": curr["temp_C"],
            "humidity": curr["humidity"],
            "condition": curr["weatherDesc"][0]["value"]
        })
    except Exception as e:
        return jsonify({"error": f"सर्वर एरर: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=True)
