def register_and_get_token(client):
    response = client.post(
        "/api/auth/register",
        json={
            "email": "owner@example.com",
            "password": "supersecure123",
            "full_name": "Owner User",
        },
    )

    return response.json["access_token"]


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_create_list_and_filter_expenses(client):
    token = register_and_get_token(client)

    create_response = client.post(
        "/api/expenses",
        headers=auth_headers(token),
        json={
            "title": "Figma subscription",
            "amount": 24,
            "category": "Software",
            "spent_on": "2026-04-10",
            "notes": "Monthly design tools",
        },
    )

    assert create_response.status_code == 201
    expense_id = create_response.json["item"]["id"]

    second_response = client.post(
        "/api/expenses",
        headers=auth_headers(token),
        json={
            "title": "Train ticket",
            "amount": 14.5,
            "category": "Travel",
            "spent_on": "2026-04-12",
        },
    )

    assert second_response.status_code == 201

    list_response = client.get("/api/expenses", headers=auth_headers(token))
    assert list_response.status_code == 200
    assert len(list_response.json["items"]) == 2

    filtered_response = client.get(
        "/api/expenses?category=Travel",
        headers=auth_headers(token),
    )
    assert filtered_response.status_code == 200
    assert len(filtered_response.json["items"]) == 1
    assert filtered_response.json["items"][0]["category"] == "Travel"

    update_response = client.patch(
        f"/api/expenses/{expense_id}",
        headers=auth_headers(token),
        json={"amount": 29},
    )
    assert update_response.status_code == 200
    assert update_response.json["item"]["amount"] == 29


def test_summary_and_delete_flow(client):
    token = register_and_get_token(client)

    first_expense = client.post(
        "/api/expenses",
        headers=auth_headers(token),
        json={
            "title": "Domain renewal",
            "amount": 19,
            "category": "Tools",
            "spent_on": "2026-04-03",
        },
    )

    second_expense = client.post(
        "/api/expenses",
        headers=auth_headers(token),
        json={
            "title": "Coffee meeting",
            "amount": 8,
            "category": "Client",
            "spent_on": "2026-04-07",
        },
    )

    assert first_expense.status_code == 201
    assert second_expense.status_code == 201

    summary_response = client.get(
        "/api/expenses/summary?year=2026&month=4",
        headers=auth_headers(token),
    )
    assert summary_response.status_code == 200
    assert summary_response.json["total_amount"] == 27
    assert summary_response.json["expense_count"] == 2

    delete_response = client.delete(
        f"/api/expenses/{first_expense.json['item']['id']}",
        headers=auth_headers(token),
    )
    assert delete_response.status_code == 200
    assert delete_response.json["message"] == "Expense deleted."
