from flask import Flask, request, send_file, render_template_string
import os
from .formatter import generate_file
import json

app = Flask(__name__)

html_template = '''
<!DOCTYPE html>
<html>
<head>
    <title>File Generator Hub</title>
    <style>
        body { font-family: Calibri, sans-serif; max-width: 1000px; margin: 50px auto; padding: 20px; background: #f5f5f5; }
        .container { background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #003366; }
        .tabs { display: flex; gap: 10px; margin: 20px 0; border-bottom: 2px solid #003366; }
        .tab-btn { padding: 12px 24px; background: #f0f0f0; border: none; cursor: pointer; border-radius: 4px 4px 0 0; font-size: 14px; font-weight: bold; }
        .tab-btn.active { background: #003366; color: white; }
        .tab-content { display: none; padding: 20px; }
        .tab-content.active { display: block; }
        textarea { width: 100%; height: 300px; padding: 10px; font-family: monospace; border: 1px solid #ccc; border-radius: 4px; }
        input, select { width: 100%; padding: 8px; margin: 10px 0; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; }
        button { background: #003366; color: white; padding: 12px 24px; border: none; border-radius: 4px; cursor: pointer; font-size: 16px; margin-top: 10px; }
        button:hover { background: #002244; }
        .status { margin-top: 20px; padding: 10px; border-radius: 4px; display: none; }
        .success { background: #d4edda; color: #155724; }
        .error { background: #f8d7da; color: #721c24; }
        .copy-btn { background: #28a745; }
        .copy-btn:hover { background: #218838; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 File Generator Hub</h1>
        <p>All-in-one tool: simple text files, formatted documents, or convert text to JSON.</p>
        
        <div class="tabs">
            <button class="tab-btn active" onclick="switchTab('simple')">Simple Text File</button>
            <button class="tab-btn" onclick="switchTab('formatted')">Formatted Document</button>
            <button class="tab-btn" onclick="switchTab('converter')">Text → JSON</button>
        </div>
        
        <!-- TAB 1: SIMPLE TEXT FILE -->
        <div id="simple" class="tab-content active">
            <h3>Generate Simple Text File</h3>
            <textarea id="simpleText" placeholder="Paste your text here..."></textarea>
            <input type="text" id="simpleTitle" placeholder="Filename (without extension)">
            <button onclick="generateSimple()">Download .txt File</button>
            <div id="simpleStatus" class="status"></div>
        </div>
        
        <!-- TAB 2: FORMATTED DOCUMENT -->
        <div id="formatted" class="tab-content">
            <h3>Generate Formatted Document</h3>
            <textarea id="jsonInput" placeholder="Paste JSON here..."></textarea>
            <button onclick="generateFormatted()">Generate Document</button>
            <div id="formattedStatus" class="status"></div>
            <div style="background: #f0f0f0; padding: 15px; margin-top: 20px; border-radius: 4px; font-size: 12px;">
                <strong>Example JSON:</strong>
                <pre>{
  "format": "docx",
  "title": "Q3 Report",
  "sections": [
    {"heading": "Summary", "body": "Key findings here."},
    {"heading": "Results", "body": "Revenue up 15%."}
  ]
}</pre>
            </div>
        </div>
        
        <!-- TAB 3: TEXT TO JSON CONVERTER -->
        <div id="converter" class="tab-content">
            <h3>Convert Plain Text to JSON</h3>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
                <div>
                    <label>Plain Text Input:</label>
                    <textarea id="plainText" placeholder="Paste plain text here..."></textarea>
                    <input type="text" id="convTitle" placeholder="Report Title">
                    <select id="convFormat">
                        <option value="docx">DOCX</option>
                        <option value="pptx">PPTX</option>
                        <option value="xlsx">XLSX</option>
                    </select>
                    <button onclick="convert()">Convert to JSON</button>
                </div>
                <div>
                    <label>JSON Output:</label>
                    <textarea id="jsonOutput" placeholder="JSON will appear here..." readonly></textarea>
                    <button class="copy-btn" onclick="copyJSON()">Copy JSON</button>
                </div>
            </div>
            <div id="converterStatus" class="status"></div>
        </div>
        
    </div>

    <script>
        function switchTab(tab) {
            document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
            document.getElementById(tab).classList.add('active');
            event.target.classList.add('active');
        }
        
        function generateSimple() {
            const text = document.getElementById('simpleText').value.trim();
            const title = document.getElementById('simpleTitle').value.trim() || 'document';
            const status = document.getElementById('simpleStatus');
            
            if (!text) {
                status.className = 'status error';
                status.textContent = 'Please paste text first.';
                status.style.display = 'block';
                return;
            }
            
            fetch('/generate-simple', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ text, title })
            })
            .then(res => res.blob())
            .then(blob => {
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = title + '.txt';
                a.click();
                window.URL.revokeObjectURL(url);
                status.className = 'status success';
                status.textContent = 'Text file generated and downloading!';
                status.style.display = 'block';
            })
            .catch(err => {
                status.className = 'status error';
                status.textContent = 'Error: ' + err.message;
                status.style.display = 'block';
            });
        }
        
        function generateFormatted() {
            const jsonText = document.getElementById('jsonInput').value.trim();
            const status = document.getElementById('formattedStatus');
            
            if (!jsonText) {
                status.className = 'status error';
                status.textContent = 'Please paste JSON first.';
                status.style.display = 'block';
                return;
            }
            
            try {
                const json = JSON.parse(jsonText);
                
                fetch('/generate-formatted', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(json)
                })
                .then(res => res.blob())
                .then(blob => {
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    const fmt = json.format || 'docx';
                    const title = (json.title || 'document').replace(/\s+/g, '_');
                    a.download = title + '.' + fmt;
                    a.click();
                    window.URL.revokeObjectURL(url);
                    status.className = 'status success';
                    status.textContent = 'Formatted file generated and downloading!';
                    status.style.display = 'block';
                })
                .catch(err => {
                    status.className = 'status error';
                    status.textContent = 'Error: ' + err.message;
                    status.style.display = 'block';
                });
            } catch (e) {
                status.className = 'status error';
                status.textContent = 'Invalid JSON: ' + e.message;
                status.style.display = 'block';
            }
        }
        
        function convert() {
            const plainText = document.getElementById('plainText').value.trim();
            const title = document.getElementById('convTitle').value.trim() || 'Document';
            const format = document.getElementById('convFormat').value;
            const status = document.getElementById('converterStatus');
            
            if (!plainText) {
                status.className = 'status error';
                status.textContent = 'Please paste text first.';
                status.style.display = 'block';
                return;
            }
            
            const lines = plainText.split('\\n').filter(l => l.trim());
            const sections = [];
            let currentHeading = 'Overview';
            let currentBody = [];
            
            lines.forEach(line => {
                if (line.match(/^#+\\s/) || (line.length < 50 && !line.startsWith('-'))) {
                    if (currentBody.length > 0) {
                        sections.push({ heading: currentHeading, body: currentBody.join('\\n') });
                        currentBody = [];
                    }
                    currentHeading = line.replace(/^#+\\s/, '').trim();
                } else {
                    currentBody.push(line);
                }
            });
            
            if (currentBody.length > 0) {
                sections.push({ heading: currentHeading, body: currentBody.join('\\n') });
            }
            
            const json = { format, title, sections };
            document.getElementById('jsonOutput').value = JSON.stringify(json, null, 2);
            
            status.className = 'status success';
            status.textContent = 'Converted! Click "Copy JSON" to use it in the Formatted Document tab.';
            status.style.display = 'block';
        }
        
        function copyJSON() {
            const json = document.getElementById('jsonOutput').value;
            if (!json) {
                alert('No JSON to copy.');
                return;
            }
            navigator.clipboard.writeText(json).then(() => {
                alert('JSON copied to clipboard!');
            });
        }
    </script>
</body>
</html>
'''

@app.route("/", methods=["GET"])
def home():
    return render_template_string(html_template)

@app.route("/generate-simple", methods=["POST"])
def generate_simple():
    try:
        data = request.get_json()
        text = data.get("text", "")
        title = data.get("title", "document")
        
        filename = f"/tmp/{title}.txt"
        with open(filename, "w") as f:
            f.write(text)
        
        return send_file(filename, as_attachment=True, download_name=f"{title}.txt")
    except Exception as e:
        return {"error": str(e)}, 500

@app.route("/generate-formatted", methods=["POST"])
def generate_formatted():
    try:
        json_input = request.get_json(force=True)
        if not json_input or "format" not in json_input:
            return {"error": "missing 'format' key"}, 400
        
        output_path = generate_file(json_input)
        return send_file(output_path, as_attachment=True, download_name=os.path.basename(output_path))
    except Exception as e:
        return {"error": str(e)}, 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    app.run(host="0.0.0.0", port=port, debug=False)
