"""One-shot worker for a single pre-bound job. Only the test coordinator can arm a retry."""
import http.client
import json
import sqlite3
import sys


def main():
    route = json.loads(sys.stdin.readline())
    with sqlite3.connect("jobs.db", isolation_level=None) as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("""SELECT command FROM job, lease_permission WHERE
                           job.action = ? AND job.phase = 'READY' AND lease_permission.decision = 'OPEN'
                           AND lease_permission.writer = ?""",
                         (route["action"], route["writer"])).fetchone()
        if row is None:
            db.rollback()
            return {"sent": False}
        # Durable possible delivery precedes network I/O. A local queue stop
        # can no longer recall an instruction after this handoff.
        db.execute("UPDATE job SET phase='IN_FLIGHT', attempts=attempts+1")
        db.commit()
    if route["pause"]:
        print("LEASED", flush=True)
        if sys.stdin.readline().strip() != "continue":
            return {"sent": False}
    conn = http.client.HTTPConnection("127.0.0.1", route["port"], timeout=5)
    try:
        conn.request("POST", "/command", body=row[0],
                     headers={"Authorization": "Bearer " + route["access"]})
        response = conn.getresponse()
        return {"sent": True, "code": response.status, "item": json.loads(response.read())}
    except (OSError, http.client.HTTPException):
        return {"sent": True, "unknown": True}
    finally:
        conn.close()


if __name__ == "__main__":
    print(json.dumps(main()), flush=True)
