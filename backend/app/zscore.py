"""
Z-score estimation and program eligibility logic.

IMPORTANT: Real UGC Z-scores are computed per-subject against the national
mean and standard deviation for that exam year, which the UGC/Department of
Examinations does not publish in a simple reusable form. The function below
is a SIMPLIFIED PLACEHOLDER heuristic (marks-to-zscore approximation) so the
rest of the application (eligibility checks, program matching) can be built
and tested end to end. Before using this for real student guidance, replace
`estimate_zscore` with either:
  (a) an official Z-score calculator/API if one becomes available, or
  (b) a properly calibrated statistical model using published subject
      mean/SD data for the relevant exam year.
"""

from .db import get_connection
import json

# Rough heuristic: assume marks are 0-100, and approximate a z-like score
# by treating 65 as an approximate mean and 15 as an approximate spread.
# This is NOT an official Z-score and should be clearly labeled as an
# estimate in the UI.
ASSUMED_MEAN = 65
ASSUMED_SD = 15


def estimate_zscore(subject_marks):
    """
    subject_marks: dict of {subject_name: mark(0-100)} for the 3 main subjects.
    Returns an approximate combined z-score (average of per-subject z's).
    """
    if not subject_marks:
        return 0.0

    z_values = [(mark - ASSUMED_MEAN) / ASSUMED_SD for mark in subject_marks.values()]
    return round(sum(z_values) / len(z_values), 4)


def get_eligible_programs(estimated_zscore, stream, district, year=2025):
    """
    Returns programs the student's estimated Z-score would have cleared,
    based on stored cut-off history for the given district/year, filtered
    to programs eligible for the student's stream.
    """
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT p.id, p.university, p.program_name, p.faculty, p.eligible_streams,
               c.quota_type, c.zscore_cutoff, c.district, c.year
        FROM cutoff_history c
        JOIN programs p ON p.id = c.program_id
        WHERE c.year = ? AND c.district = ?
        """,
        (year, district),
    ).fetchall()
    conn.close()

    results = []
    for row in rows:
        eligible_streams = json.loads(row["eligible_streams"])
        if stream not in eligible_streams:
            continue
        meets_cutoff = estimated_zscore >= row["zscore_cutoff"]
        results.append(
            {
                "program_id": row["id"],
                "university": row["university"],
                "program_name": row["program_name"],
                "faculty": row["faculty"],
                "quota_type": row["quota_type"],
                "zscore_cutoff": row["zscore_cutoff"],
                "year": row["year"],
                "meets_cutoff": meets_cutoff,
                "margin": round(estimated_zscore - row["zscore_cutoff"], 4),
            }
        )

    results.sort(key=lambda r: r["margin"], reverse=True)
    return results
