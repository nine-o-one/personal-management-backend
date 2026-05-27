import sys
import os
sys.modules["google._upb._message"] = None
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"

from app import create_app

app = create_app()

if __name__ == "__main__":
    # Runs the Flask server on port 5000
    app.run(host="0.0.0.0", port=5000, debug=True)
