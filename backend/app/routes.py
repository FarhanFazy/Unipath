from flask import Blueprint, jsonify, request

from .db import get_connection, get_static_reference
from .zscore import estimate_zscore, get_eligible_programs
from .claude_client import ask_counselor

api = Blueprint("api", __name__, url_prefix="/api")


# ---------- Reference data ----------

@api.get("/districts")
def districts():
    return jsonify(get_static_reference()["districts"])


@api.get("/streams")
def streams():
    return jsonify(get_static_reference()["streams"])


# ---------- Programs ----------

@api.get("/programs")
def list_programs():
    stream = request.args.get("stream")
    conn = get_connection()
    if stream:
        rows = conn.execute(
            "SELECT * FROM programs WHERE eligible_streams LIKE ?", (f'%"{stream}"%',)
        ).fetchall()
    else:
        rows = conn.execute("SELECT * FROM programs").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@api.get("/programs/<program_id>")
def program_detail(program_id):
    conn = get_connection()
    program = conn.execute("SELECT * FROM programs WHERE id = ?", (program_id,)).fetchone()
    if not program:
        conn.close()
        return jsonify({"error": "Program not found"}), 404

    cutoffs = conn.execute(
        "SELECT * FROM cutoff_history WHERE program_id = ? ORDER BY year DESC", (program_id,)
    ).fetchall()
    conn.close()

    result = dict(program)
    result["cutoff_history"] = [dict(c) for c in cutoffs]
    return jsonify(result)


# ---------- Z-score prediction ----------

@api.post("/zscore/predict")
def predict_zscore():
    data = request.get_json(force=True) or {}
    subject_marks = data.get("subject_marks")
    stream = data.get("stream")
    district = data.get("district")
    year = data.get("year", 2025)

    if not subject_marks or not stream or not district:
        return jsonify({"error": "subject_marks, stream, and district are required"}), 400

    estimated_zscore = estimate_zscore(subject_marks)
    eligible = get_eligible_programs(estimated_zscore, stream, district, year)

    return jsonify(
        {
            "estimated_zscore": estimated_zscore,
            "disclaimer": "This is an approximate estimate, not an official UGC Z-score.",
            "stream": stream,
            "district": district,
            "year": year,
            "programs": eligible,
        }
    )


# ---------- Aptitude tracker ----------

@api.post("/aptitude/attempts")
def create_attempt():
    data = request.get_json(force=True) or {}
    required = ["student_id", "test_name", "attempt_date", "score"]
    if not all(k in data for k in required):
        return jsonify({"error": f"Required fields: {', '.join(required)}"}), 400

    conn = get_connection()
    cur = conn.execute(
        """INSERT INTO aptitude_attempts (student_id, test_name, attempt_date, score, notes)
           VALUES (?, ?, ?, ?, ?)""",
        (data["student_id"], data["test_name"], data["attempt_date"], data["score"], data.get("notes")),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return jsonify({"id": new_id, **data}), 201


@api.get("/aptitude/attempts/<int:student_id>")
def get_attempts(student_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM aptitude_attempts WHERE student_id = ? ORDER BY attempt_date DESC",
        (student_id,),
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


# ---------- Counselor chat ----------

@api.post("/counselor/chat")
def counselor_chat():
    data = request.get_json(force=True) or {}
    message = data.get("message")
    student_id = data.get("student_id")
    history = data.get("history", [])

    if not message:
        return jsonify({"error": "message is required"}), 400

    try:
        reply = ask_counselor(message, history)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 503
    except Exception as e:
        return jsonify({"error": f"Counselor request failed: {e}"}), 502

    if student_id:
        conn = get_connection()
        conn.execute(
            "INSERT INTO counselor_sessions (student_id, role, message) VALUES (?, 'user', ?)",
            (student_id, message),
        )
        conn.execute(
            "INSERT INTO counselor_sessions (student_id, role, message) VALUES (?, 'assistant', ?)",
            (student_id, reply),
        )
        conn.commit()
        conn.close()

    return jsonify({"reply": reply})
