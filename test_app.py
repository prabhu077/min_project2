from app import app, contacts, next_contact_id


def setup_function():
    contacts.clear()
    app.config.update(TESTING=True)


def test_add_and_list_contact():
    client = app.test_client()

    response = client.post(
        "/",
        data={"name": "Asha", "phone": "+919876543210", "email": "asha@example.com"},
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Asha" in response.data
    assert b"+919876543210" in response.data


def test_phone_validation():
    client = app.test_client()

    response = client.post(
        "/",
        data={"name": "Bad Phone", "phone": "123-456", "email": ""},
    )

    assert response.status_code == 200
    assert b"Phone must contain 7 to 15 digits" in response.data
    assert contacts == []


def test_search_edit_and_delete():
    client = app.test_client()
    client.post(
        "/",
        data={"name": "Rahul", "phone": "9876543210", "email": "rahul@example.com"},
    )
    contact_id = contacts[0]["id"]

    search_response = client.get("/?q=rahul")
    assert b"Rahul" in search_response.data

    edit_response = client.post(
        f"/edit/{contact_id}",
        data={"name": "Rahul Kumar", "phone": "9876543211", "email": "rahul@example.com"},
        follow_redirects=True,
    )
    assert b"Rahul Kumar" in edit_response.data

    delete_response = client.post(f"/delete/{contact_id}", follow_redirects=True)
    assert delete_response.status_code == 200
    assert b"No contacts found" in delete_response.data
