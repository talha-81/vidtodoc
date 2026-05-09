from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from models.user import User
from core.security import create_access_token


def create_admin_token(db: Session) -> str:
    """Helper to create an admin user and return a token"""
    admin_user = db.query(User).filter(User.email == "admin@example.com").first()
    if not admin_user:
        admin_user = User(
            email="admin@example.com",
            username="adminUser",
            hashed_password="hashedpassword",
            is_active=True,
            is_superuser=True,
        )
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)

    return create_access_token(data={"sub": admin_user.username})


def create_normal_token(db: Session) -> str:
    """Helper to create a normal user and return a token"""
    normal_user = db.query(User).filter(User.email == "user@example.com").first()
    if not normal_user:
        normal_user = User(
            email="user@example.com",
            username="normalUser",
            hashed_password="hashedpassword",
            is_active=True,
            is_superuser=False,
        )
        db.add(normal_user)
        db.commit()
        db.refresh(normal_user)

    return create_access_token(data={"sub": normal_user.username})


def test_admin_access_denied_for_normal_user(client: TestClient, test_db: Session):
    token = create_normal_token(test_db)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/admin/users", headers=headers)
    assert response.status_code == 403

    response = client.get("/api/admin/metrics", headers=headers)
    assert response.status_code == 403


def test_admin_list_users(client: TestClient, test_db: Session):
    token = create_admin_token(test_db)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/admin/users", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "users" in data
    assert "total" in data
    assert len(data["users"]) >= 1  # At least the admin user


def test_admin_metrics(client: TestClient, test_db: Session):
    token = create_admin_token(test_db)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/admin/metrics", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "total_users" in data
    assert "total_jobs" in data
    assert "queue_status" in data


def test_admin_queue_status(client: TestClient, test_db: Session):
    token = create_admin_token(test_db)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/admin/queue-status", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "pending" in data
    assert "processing" in data


def test_admin_update_user_role(client: TestClient, test_db: Session):
    # Ensure normal user exists
    create_normal_token(test_db)
    user = test_db.query(User).filter(User.username == "normalUser").first()

    admin_token = create_admin_token(test_db)
    headers = {"Authorization": f"Bearer {admin_token}"}

    # Update to superuser
    response = client.put(
        f"/api/admin/users/{user.id}", json={"is_superuser": True}, headers=headers
    )
    assert response.status_code == 200
    assert response.json()["is_superuser"] is True

    # Revert
    response = client.put(
        f"/api/admin/users/{user.id}", json={"is_superuser": False}, headers=headers
    )
    assert response.status_code == 200
    assert response.json()["is_superuser"] is False


def test_admin_error_logs(client: TestClient, test_db: Session):
    token = create_admin_token(test_db)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/admin/errors", headers=headers)
    assert response.status_code == 200
    # It might return empty list if no logs, which IS valid
    assert isinstance(response.json(), list)


def test_admin_metrics_enhanced(client: TestClient, test_db: Session):
    token = create_admin_token(test_db)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/admin/metrics", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "daily_active_users" in data
    assert "total_videos_processed" in data
