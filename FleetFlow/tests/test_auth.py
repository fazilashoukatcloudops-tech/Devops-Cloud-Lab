def test_login_page_renders(client):
    resp = client.get("/login")
    assert resp.status_code == 200
    assert b"Sign in" in resp.data


def test_protected_route_redirects_to_login(client):
    resp = client.get("/")
    assert resp.status_code == 302
    assert "/login" in resp.headers["Location"]


def test_login_with_wrong_password(client):
    resp = client.post(
        "/login",
        data={"username": "testadmin", "password": "wrong"},
        follow_redirects=True,
    )
    assert b"Invalid" in resp.data


def test_login_with_correct_password(client):
    resp = client.post(
        "/login",
        data={"username": "testadmin", "password": "testpass"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Welcome" in resp.data
