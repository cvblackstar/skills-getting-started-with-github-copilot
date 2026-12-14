from fastapi.testclient import TestClient

from src.app import activities, app


client = TestClient(app)


def test_duplicate_signup_is_rejected_without_adding_participant():
    activity_name = "Chess Club"
    email = "duplicate-signup-test@mergington.edu"
    participants = activities[activity_name]["participants"]
    original_participants = participants.copy()

    try:
        first_response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )
        duplicate_response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )

        assert first_response.status_code == 200
        assert duplicate_response.status_code == 400
        assert duplicate_response.json() == {
            "detail": "Student is already signed up"
        }
        assert participants.count(email) == 1
    finally:
        participants[:] = original_participants


def test_unregister_removes_participant_from_activity():
    activity_name = "Chess Club"
    email = "unregister-test@mergington.edu"
    participants = activities[activity_name]["participants"]
    original_participants = participants.copy()
    participants.append(email)

    try:
        response = client.delete(
            f"/activities/{activity_name}/signup",
            params={"email": email},
        )

        assert response.status_code == 200
        assert response.json() == {
            "message": f"Unregistered {email} from {activity_name}"
        }
        assert email not in participants
    finally:
        participants[:] = original_participants


def test_unregister_rejects_student_not_signed_up():
    response = client.delete(
        "/activities/Chess Club/signup",
        params={"email": "not-signed-up@mergington.edu"},
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Student is not signed up for this activity"
    }
