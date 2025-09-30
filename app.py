from datetime import datetime, timezone
from flask import Flask, request, jsonify
from flask_cors import CORS
from pydantic import ValidationError
from models import SurveySubmission, StoredSurveyRecord
from storage import append_json_line

# Create the Flask app
app = Flask(__name__)
@app.route("/ping")
def ping():
    return jsonify({
        "message": "API is alive",
        "status": "ok",
        "utc_time": datetime.now(timezone.utc).isoformat()
    })

CORS(app)
# app.py (add these imports near the top)
import hashlib
from datetime import datetime, timezone
from pydantic import ValidationError
from flask import Flask, request, jsonify

# existing imports you already have:
# from models import SurveySubmission, StoredSurveyRecord
# from storage import append_json_line

def sha256_hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

@app.route("/v1/survey", methods=["POST"])
def submit_survey():
    try:
        payload = request.get_json(force=True)
        # Validate incoming payload (will raise pydantic ValidationError on bad data)
        submission = SurveySubmission(**payload)

        # Capture or prefer the user_agent in request headers when not supplied
        user_agent = submission.user_agent or request.headers.get("User-Agent")

        # Compute submission_id if not provided by front end:
        if submission.submission_id:
            submission_id = submission.submission_id
        else:
            now_hour = datetime.utcnow().strftime("%Y%m%d%H")  # YYYYMMDDHH (UTC)
            # use raw email + now_hour to create deterministic submission_id
            submission_id = sha256_hash(f"{submission.email}{now_hour}")

        # Hash PII BEFORE creating the stored record
        hashed_email = sha256_hash(submission.email)
        hashed_age = sha256_hash(str(submission.age))

        stored = StoredSurveyRecord(
            name=submission.name,
            email=hashed_email,
            age=hashed_age,
            consent=submission.consent,
            rating=submission.rating,
            comments=submission.comments,
            user_agent=user_agent,
            submission_id=submission_id,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

        # append_json_line should safely write one JSON line to data/survey.ndjson
        append_json_line(stored.dict())

        return jsonify({"status": "ok", "submission_id": submission_id}), 201

    except ValidationError as e:
        # pydantic validation errors -> return 422 with details
        return jsonify({"status": "error", "errors": e.errors()}), 422

    except Exception as exc:
        # unexpected error
        return jsonify({"status": "error", "detail": str(exc)}), 500
if __name__ == "__main__":
    app.run(debug=True, port=5000)
