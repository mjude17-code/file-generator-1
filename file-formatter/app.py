from flask import Flask, request, send_file
import os
from formatter import generate_file

app = Flask(__name__)

@app.route("/generate", methods=["POST"])
def generate():
    try:
        json_input = request.get_json(force=True)
        if not json_input or "format" not in json_input:
            return {"error": "missing 'format' key"}, 400
        
        output_path = generate_file(json_input)
        return send_file(output_path, as_attachment=True, download_name=os.path.basename(output_path))
    except Exception as e:
        return {"error": str(e)}, 500

@app.route("/", methods=["GET"])
def root():
    return {"status": "ok", "endpoint": "/generate"}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    app.run(host="0.0.0.0", port=port, debug=False)
