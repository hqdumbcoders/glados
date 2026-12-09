import uuid

def test_create_user_success(client):
    response = client.post(
        "/api/v1/users",
        json={"username": "testuser", "password": "secret123", "telegram_id": 12345}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert data["telegram_id"] == 12345
    assert "id" in data

def test_get_user_success(client):
    create_response = client.post(
        "/api/v1/users",
        json={"username": "get_user", "password": "secret123", "telegram_id": 111}
    )
    user_id = create_response.json()["external_id"]

    response = client.get(f"/api/v1/users/{user_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["external_id"] == user_id
    assert data["username"] == "get_user"

def test_create_user_duplicate_telegram_id(client):
    client.post(
        "/api/v1/users",
        json={"username": "user_one", "password": "secret123", "telegram_id": 999}
    )
    
    response = client.post(
        "/api/v1/users",
        json={"username": "user_two", "password": "secret123", "telegram_id": 999}
    )
    
    assert response.status_code == 400
    data = response.json()
    assert data["detail"] == "User with this telegram_id already exists"

def test_update_own_profile_success(client):
    create_response = client.post(
        "api/v1/users",
        json={"username": "update_user", "password": "secret123"}
    )
    user_id = create_response.json()["external_id"]
    response = client.put(
        f"api/v1/users/{user_id}",
        json={"first_name": "Ivan", "last_name": "Ivanov"},
        headers={
            "X-User-Id": user_id,
            "X-User-Role": "user"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert data["first_name"] == "Ivan"
    assert data["last_name"] == "Ivanov"

def test_update_other_profile_forbidden(client):
    user1_response = client.post(
        "/api/v1/users",
        json={"username": "victim_user", "password": "secret123"}
    )
    user1_id = user1_response.json()["external_id"]

    user2_response = client.post(
        "/api/v1/users",
        json={"username": "hacker_user", "password": "secret123"}
    )
    user2_id = user2_response.json()["external_id"]

    response = client.put(
        f"/api/v1/users/{user1_id}",
        json={"first_name": "Hacked"},
        headers={
            "X-User-Id": user2_id,
            "X-User-Role": "user"
        }
    )
    
    assert response.status_code == 403
    assert response.json()["detail"] == "You don't have permission to update this profile"

def test_admin_blocks_user_and_login_fails(client):
    victim_response = client.post(
        "/api/v1/users",
        json={"username": "block_victim", "password": "secret123"}
    )
    victim_id = victim_response.json()["external_id"]

    block_response = client.patch(
        f"/api/v1/users/{victim_id}/status",
        json={"status": "BLOCKED"},
        headers={"X-User-Role": "admin"}
    )

    assert block_response.status_code == 200
    assert block_response.json()["status"] == "BLOCKED"

    login_response = client.post(
        "/api/v1/auth/login",
        json={"username": "block_victim", "password": "secret123"}
    )

    assert login_response.status_code == 403
    assert login_response.json()["detail"] == "Account is blocked"

def test_non_admin_cannot_block_user(client):
    user_response = client.post(
        "/api/v1/users",
        json={"username": "normal_user", "password": "secret123"}
    )
    user_id = user_response.json()["external_id"]
    response = client.patch(
        f"/api/v1/users/{user_id}/status",
        json={"status": "BLOCKED"},
        headers={"X-User-Role": "user"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "Only admins can change user status"

def test_admin_delete_user_success(client):
    # Генерируем уникальное имя
    unique_username = f"delete_admin_{uuid.uuid4().hex[:6]}"
    
    user_response = client.post(
        "/api/v1/users",
        json={"username": unique_username, "password": "secret123"}
    )
    user_id = user_response.json()["external_id"]

    delete_response = client.delete(
        f"/api/v1/users/{user_id}",
        headers={"X-User-Id": "admin_id", "X-User-Role": "admin"}
    )
    assert delete_response.status_code == 204

def test_user_delete_self_success(client):
    # Генерируем уникальное имя
    unique_username = f"delete_self_{uuid.uuid4().hex[:6]}"
    
    user_response = client.post(
        "/api/v1/users",
        json={"username": unique_username, "password": "secret123"}
    )
    user_id = user_response.json()["external_id"]

    delete_response = client.delete(
        f"/api/v1/users/{user_id}",
        headers={"X-User-Id": user_id, "X-User-Role": "user"}
    )
    assert delete_response.status_code == 204