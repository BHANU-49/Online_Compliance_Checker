from flask import Flask, render_template, request, jsonify, send_file
import os, uuid, datetime
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

from checker.crawler import crawl_site
from checker.rules import run_all_checks
from checker.report import generate_pdf_report

app = Flask(__name__)
REPORTS_DIR = os.path.join(os.path.dirname(__file__), "reports")
os.makedirs(REPORTS_DIR, exist_ok=True)

scan_results = {}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/scan", methods=["POST"])
def scan():
    data = request.get_json()
    url = data.get("url", "").strip()
    if not url:
        return jsonify({"error": "URL is required"}), 400
    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    scan_id = str(uuid.uuid4())
    try:
        crawled = crawl_site(url)
        results = run_all_checks(url, crawled)
        results["scan_id"] = scan_id
        results["url"] = url
        results["timestamp"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        results["demo_mode"] = crawled.get("demo_mode", False)
        scan_results[scan_id] = results
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/report/<scan_id>")
def download_report(scan_id):
    result = scan_results.get(scan_id)
    if not result:
        return jsonify({"error": "Report not found. Please run a new scan."}), 404
    path = os.path.join(REPORTS_DIR, f"{scan_id}.pdf")
    generate_pdf_report(result, path)
    return send_file(path, as_attachment=True, download_name="compliance_report.pdf")

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
