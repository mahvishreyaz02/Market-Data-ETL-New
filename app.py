from flask import Flask, request, jsonify
import subprocess
import os

"""
A Flask API to trigger a market data ETL process

Provides endpoints to check the API status and to run the main ETL
script (main.py) via a subprocess
"""

app = Flask(__name__)


@app.route("/")
def home():
    """Returns a simple JSON message indicating the API is running"""
    return jsonify({"message": "Market Data ETL API is running"})


@app.route("/run_etl", methods=["POST"])
def run_etl():
    """
    Triggers the ETL subprocess based on JSON payload

    Expects a JSON body with 'vendor', 'interface', 'start_date',
    and 'end_date', 'symbols' is optional

    Returns:
        JSON response with the success message and process output
        or an error message and details
    """
    try:
        data = request.get_json()
        vendor = data.get("vendor")
        interface = data.get("interface")
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        symbols = data.get("symbols")

        required_params = [vendor, interface, start_date, end_date]
        if not all(required_params):
            error_msg = (
                "Missing required parameters: "
                "vendor, interface, start_date, end_date"
            )
            return jsonify({"error": error_msg}), 400

        cmd = [
            "python",
            "main.py",
            vendor,
            interface,
            "--start_date", start_date,
            "--end_date", end_date,
        ]

        # Check if symbols are provided and are a list
        if symbols and isinstance(symbols, list):
            cmd.append("--symbols")
            # Appends each item in the list as a separate argument
            cmd.extend(symbols)

        result = subprocess.run(
            cmd, capture_output=True, text=True, check=False
        )

        if result.returncode == 0:
            return jsonify({
                "message": "ETL process completed successfully.",
                "details": result.stdout
            })
        else:
            return jsonify({
                "error": "ETL process failed.",
                "details": result.stderr or result.stdout
            }), 500

    except Exception as e:
        error_details = f"An unexpected error occurred: {str(e)}"
        return jsonify({"error": error_details}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)