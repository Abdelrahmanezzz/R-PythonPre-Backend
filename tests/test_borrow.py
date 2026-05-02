from app.models.user import User


def create_admin(client, db):
    client.post("/auth/register", json={
        "username": "adminuser",
        "email": "admin@test.com",
        "password": "123456"
    })

    user = db.query(User).filter_by(username="adminuser").first()
    user.role = "admin"
    db.commit()

    login = client.post("/auth/login", json={
        "username": "adminuser",
        "password": "123456"
    })

    return login.json()["access_token"]


def create_member(client):
    client.post("/auth/register", json={
        "username": "memberuser",
        "email": "member@test.com",
        "password": "123456"
    })

    login = client.post("/auth/login", json={
        "username": "memberuser",
        "password": "123456"
    })

    return login.json()["access_token"]


def create_book_as_admin(client, db):
    token = create_admin(client, db)

    response = client.post(
        "/books/",
        json={
            "title": "borrow book",
            "author": "author",
            "isbn": "borrowisbn",
            "total_copies": 2
        },
        headers={"Authorization": f"Bearer {token}"}
    )

    return response.json()["id"]


def test_borrow_success(client, db):
    book_id = create_book_as_admin(client, db)
    token = create_member(client)

    response = client.post(
        f"/borrow/{book_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["is_returned"] is False


def test_borrow_limit(client, db):
    book_id = create_book_as_admin(client, db)
    token = create_member(client)

    for i in range(3):
        client.post(
            f"/borrow/{book_id}",
            headers={"Authorization": f"Bearer {token}"}
        )

    response = client.post(
        f"/borrow/{book_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 400


def test_return_book(client, db):
    book_id = create_book_as_admin(client, db)
    token = create_member(client)

    client.post(
        f"/borrow/{book_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    response = client.post(
        f"/borrow/return/{book_id}",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["is_returned"] is True