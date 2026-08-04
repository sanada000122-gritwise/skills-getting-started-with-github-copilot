import asyncio
from copy import deepcopy

import pytest
import httpx

from src.app import activities, app


def make_request(method: str, path: str, **kwargs):
    async def _request():
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
            request = getattr(client, method.lower())
            return await request(path, **kwargs)

    return asyncio.run(_request())


@pytest.fixture(autouse=True)
def reset_activities():
    original_state = deepcopy(activities)
    yield
    activities.clear()
    activities.update(deepcopy(original_state))


def test_get_activities_returns_activity_catalog():
    response = make_request("get", "/activities")

    assert response.status_code == 200
    payload = response.json()
    assert "Chess Club" in payload
    assert payload["Chess Club"]["description"]
    assert payload["Chess Club"]["participants"] == [
        "michael@mergington.edu",
        "daniel@mergington.edu",
    ]


def test_signup_for_activity_adds_participant():
    response = make_request(
        "post",
        "/activities/Chess Club/signup?email=newstudent@mergington.edu",
    )

    assert response.status_code == 200
    assert response.json()["message"] == (
        "Signed up newstudent@mergington.edu for Chess Club"
    )

    activity_response = make_request("get", "/activities")
    assert "newstudent@mergington.edu" in activity_response.json()["Chess Club"]["participants"]


def test_signup_rejects_duplicate_participant():
    response = make_request(
        "post",
        "/activities/Chess Club/signup?email=michael@mergington.edu",
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"


def test_unregister_participant_from_activity():
    response = make_request(
        "post",
        "/activities/Chess Club/unregister?email=michael@mergington.edu",
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Unregistered michael@mergington.edu from Chess Club"

    activity_response = make_request("get", "/activities")
    activities_payload = activity_response.json()
    assert "michael@mergington.edu" not in activities_payload["Chess Club"]["participants"]


def test_unregister_unknown_participant_returns_400():
    response = make_request(
        "post",
        "/activities/Chess Club/unregister?email=ghost@mergington.edu",
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student is not signed up for this activity"


def test_unregister_participant_not_found_returns_404():
    response = make_request(
        "post",
        "/activities/Unknown Activity/unregister?email=student@example.com",
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
