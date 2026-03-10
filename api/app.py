import sys
import os
from flask import Flask, render_template, request, jsonify, send_file

# ------------------------------------------------------
# Add project root to PYTHONPATH
# ------------------------------------------------------
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# ------------------------------------------------------
# Imports from project
# ------------------------------------------------------
from src.load.run_field_health import run_from_ui
from src.metadata.get_object_fields import get_object_fields
from pipelines.daily_field_health_pipeline import run_daily_pipeline

# ------------------------------------------------------
# App Init
# ------------------------------------------------------
app = Flask(__name__, template_folder="templates")

OUTPUT_DIR = "data/output"

# ------------------------------------------------------
# Salesforce Base URL (for Fix buttons)
# ------------------------------------------------------
SF_BASE_URL = os.getenv("SF_BASE_URL")

if not SF_BASE_URL:
    print("⚠️ WARNING: SF_BASE_URL not set in environment")

# ------------------------------------------------------
# Helper: Build Salesforce Fix URL
# ------------------------------------------------------
def build_fix_url(object_name, field_name):
    return (
        f"{SF_BASE_URL}/lightning/setup/ObjectManager/"
        f"{object_name}/FieldsAndRelationships/"
        f"{field_name}/view"
    )

# ------------------------------------------------------
# Home Page
# ------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")

# ------------------------------------------------------
# Fetch Fields for Object
# ------------------------------------------------------
@app.route("/get-fields")
def get_fields():
    object_name = request.args.get("object")

    if not object_name:
        return jsonify({"error": "Please enter an Object API Name"}), 400

    try:
        print(f"🔍 Fetching fields for object: {object_name}")

        fields = get_object_fields(object_name)

        if not fields:
            return jsonify({
                "error": f"Object '{object_name}' not found in this Salesforce org"
            }), 404

        field_names = [
            f["api_name"]
            for f in fields
            if isinstance(f, dict) and "api_name" in f
        ]

        return jsonify(field_names)

    except Exception as e:
        print("❌ Object not found:", str(e))

        return jsonify({
            "error": f"🚫 Object '{object_name}' does not exist in your Salesforce org"
        }), 404

# ------------------------------------------------------
# Analyze Fields (Single Field Health)
# ------------------------------------------------------
@app.route("/analyze", methods=["POST"])
def analyze():

    data = request.json

    object_name = data.get("object")
    fields = data.get("fields", [])
    write_back = data.get("write_back", False)

    if not object_name or not fields:
        return jsonify({"error": "Object and fields required"}), 400

    try:
        print("🚀 Running Field Health")
        print("Object:", object_name)
        print("Fields:", fields)
        print("Write back to Salesforce:", write_back)

        df = run_from_ui(object_name, fields, write_back)

        if df is None or df.empty:
            return jsonify({"results": []})

        results = df.to_dict(orient="records")

        # -------------------------------------------------
        # Category Driven Suggested Fix Intelligence
        # -------------------------------------------------
        for r in results:

            fixes = []
            category = str(r.get("health_category", "")).lower()

            if category == "healthy":
                fixes.append("No action required — monitor usage trends")

            elif category == "risky":

                if r.get("population_rate", 1) < 0.6:
                    fixes.append(
                        "Consider making field required or deprecating unused field"
                    )

                if r.get("freshness_score", 100) < 40:
                    fixes.append(
                        "Create Flow/Workflow to auto-update this field"
                    )

                if r.get("entropy_score", 0) > 80:
                    fixes.append(
                        "Standardize values or convert to Picklist"
                    )

                if r.get("volatility_score", 0) > 30:
                    fixes.append(
                        "Restrict frequent updates using validation rule"
                    )

            if not fixes:
                fixes.append("Monitor field behaviour")

            r["suggested_fix"] = " | ".join(fixes)

        # -------------------------------------------------
        # Add Salesforce Fix URLs
        # -------------------------------------------------
        for r in results:
            r["fix_url"] = build_fix_url(
                r["object_name"],
                r["field_name"]
            )

        return jsonify({"results": results})

    except Exception as e:
        print("❌ Analyze error:", str(e))
        return jsonify({"error": str(e)}), 500


# ------------------------------------------------------
# 🚀 Run Full Pipeline from UI
# ------------------------------------------------------
@app.route("/run-pipeline", methods=["POST"])
def run_pipeline():

    data = request.json
    write_back = data.get("write_back", False)

    try:
        print("🚀 Running Full Field Health Pipeline")

        csv_path, excel_path = run_daily_pipeline(write_back=write_back)

        return jsonify({
            "status": "success",
            "csv_file": csv_path,
            "excel_file": excel_path
        })

    except Exception as e:
        print("❌ Pipeline error:", str(e))
        return jsonify({"error": str(e)}), 500


# ------------------------------------------------------
# 📥 Download Generated Files
# ------------------------------------------------------
# @app.route("/download")
# def download():

#     file_path = request.args.get("path")

#     if not file_path:
#         return jsonify({"error": "File path required"}), 400

#     if not os.path.exists(file_path):
#         return jsonify({"error": "File not found"}), 404

#     return send_file(file_path, as_attachment=True)

@app.route("/download")
def download():

    file_path = request.args.get("path")

    if not file_path:
        return jsonify({"error": "File path required"}), 400

    # Convert to absolute path from project root
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    abs_path = os.path.join(project_root, file_path)

    if not os.path.exists(abs_path):
        return jsonify({"error": f"File not found: {abs_path}"}), 404

    return send_file(abs_path, as_attachment=True)


# ------------------------------------------------------
# Run Server
# ------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)