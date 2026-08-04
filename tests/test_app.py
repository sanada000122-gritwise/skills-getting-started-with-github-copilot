from fastapi.testclient import TestClient

from src.app import app


client = TestClient(app)


def test_unregister_participant_from_activity():
    response = client.post(
        "/activities/Chess Club/unregister?email=michael@mergington.edu"
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Unregistered michael@mergington.edu from Chess Club"

    activity_response = client.get("/activities")
    activities = activity_response.json()
    assert "michael@mergington.edu" not in activities["Chess Club"]["participants"]


def test_unregister_participant_not_found_returns_404():
    response = client.post(
        "/activities/Unknown Activity/unregister?email=student@example.com"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
