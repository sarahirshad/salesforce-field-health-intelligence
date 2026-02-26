import sys
import os
from flask import Flask, render_template, request, jsonify

# ------------------------------------------------------
# Add project root to PYTHONPATH
# ------------------------------------------------------
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# ------------------------------------------------------
# Imports from project
# ------------------------------------------------------
from src.load.run_field_health import run_from_ui
from src.metadata.get_object_fields import get_object_fields

# ------------------------------------------------------
# App Init
# ------------------------------------------------------
app = Flask(__name__, template_folder="templates")

# ------------------------------------------------------
# Salesforce Base URL (for Fix buttons)
# Example:
# https://yourdomain.lightning.force.com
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
# @app.route("/get-fields")
# def get_fields():
#     object_name = request.args.get("object")

#     if not object_name:
#         return jsonify([])

#     try:
#         print(f"🔍 Fetching fields for object: {object_name}")

#         fields = get_object_fields(object_name)

#         print(f"✅ Raw fields returned: {fields}")

#         # Extract api_name only
#         field_names = [
#             f["api_name"]
#             for f in fields
#             if isinstance(f, dict) and "api_name" in f
#         ]

#         print(f"✅ Returning {len(field_names)} fields for {object_name}")

#         return jsonify(field_names)

#     except Exception as e:
#         print("❌ Error in /get-fields:", str(e))
#         return jsonify({"error": str(e)}), 500

@app.route("/get-fields")
def get_fields():
    object_name = request.args.get("object")

    if not object_name:
        return jsonify({"error": "Please enter an Object API Name"}), 400

    try:
        print(f"🔍 Fetching fields for object: {object_name}")

        fields = get_object_fields(object_name)

        # If object exists but no fields returned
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
# Analyze Fields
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
        # 🔥 Category-Driven Suggested Fix Intelligence
        # -------------------------------------------------
        for r in results:

            fixes = []

            category = str(r.get("health_category", "")).lower()

            # =====================================================
            # 🟢 HEALTHY FIELDS → NO FIXES
            # =====================================================
            if category == "healthy":
                fixes.append("No action required — monitor usage trends")

            # =====================================================
            # 🔴 RISKY FIELDS → REAL FIX ENGINE
            # =====================================================
            elif category == "risky":

                # Low population
                if r.get("population_rate", 1) < 0.6:
                    fixes.append(
                        "Consider making field required or deprecating unused field"
                    )

                # Low freshness
                if r.get("freshness_score", 100) < 40:
                    fixes.append(
                        "Create Flow/Workflow to auto-update this field"
                    )

                # High entropy
                if r.get("entropy_score", 0) > 80:
                    fixes.append(
                        "Standardize values or convert to Picklist"
                    )

                # High volatility
                if r.get("volatility_score", 0) > 30:
                    fixes.append(
                        "Restrict frequent updates using validation rule"
                    )

            # =====================================================
            # DEFAULT FALLBACK
            # =====================================================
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
# Run Server
# ------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
