from conftest import PASSWORD


def create(client, endpoint, payload, headers):
    response = client.post("/api/" + endpoint, json=payload, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def me(client, headers):
    return client.get("/api/auth/me", headers=headers).json()


def test_authentication_and_role_boundaries(client, login):
    assert client.get("/api/customers").status_code == 401
    assert client.get("/api/customers", headers={"Authorization": "Bearer invalid"}).status_code == 401
    assert client.post("/api/auth/token", data={"username": "admin@example.com", "password": "bad"}).status_code == 401
    sales, support, admin = (login(role) for role in ("sales", "support", "admin"))
    assert me(client, admin)["role"] == "admin"
    assert "password_hash" not in me(client, admin)
    for path in ("employees", "teams", "settings", "activity", "dashboard/admin", "tickets"):
        assert client.get("/api/" + path, headers=sales).status_code == 403
    for path in ("leads", "tasks", "dashboard/sales"):
        assert client.get("/api/" + path, headers=support).status_code == 403
    for slug in ("customer-support", "investigation", "lead-qualification", "sentiment-churn"):
        path = f"/api/ai/{slug}/status"
        allowed, denied = (support, sales) if slug in ("customer-support", "investigation") else (sales, support)
        result = client.get(path, headers=allowed)
        assert result.status_code == 200
        assert result.json()["status"] == "planned"
        assert result.json()["key"] == slug
        assert client.get(path, headers=denied).status_code == 403
        assert client.get(path, headers=admin).status_code == 200


def test_employee_workflow_and_token_revocation(client, login):
    admin, sales = login("admin"), login("sales")
    profile = me(client, sales)
    employee = create(client, "employees", {
        "name": "Priya Verma", "email": "priya@example.com", "role": "support", "password": PASSWORD,
    }, admin)
    assert employee["active"]
    assert "password" not in employee and "password_hash" not in employee
    endpoint = f"/api/employees/{profile['id']}"
    payload = {key: profile[key] for key in ("name", "email", "role", "active")}
    payload["active"] = False
    assert client.put(endpoint, json=payload, headers=admin).status_code == 200
    assert client.get("/api/auth/me", headers=sales).status_code == 401
    assert client.post("/api/auth/token", data={"username": profile["email"], "password": PASSWORD}).status_code == 401
    payload["active"] = True
    payload["role"] = "support"
    assert client.put(endpoint, json=payload, headers=admin).status_code == 200
    assert client.get("/api/auth/me", headers=sales).status_code == 401
    assert me(client, login("sales"))["role"] == "support"
    assert client.get("/api/employees?role=support&active=true", headers=admin).json()["total"] == 4


def test_customer_lead_pipeline_followup_and_assignment(client, login):
    sales, peer, support, admin = (login(role) for role in ("sales", "other_sales", "support", "admin"))
    customer = create(client, "customers", {
        "name": "Olivia Stone", "email": "olivia@example.com", "company": "Northline Studio",
    }, sales)
    endpoint = f"/api/customers/{customer['id']}"
    assert client.post("/api/customers", headers=sales, json={"name": "Duplicate", "email": "OLIVIA@example.com"}).status_code == 409
    assert client.put(endpoint, headers=sales, json={
        "name": customer["name"], "email": customer["email"], "status": "active",
    }).status_code == 200
    create(client, f"customers/{customer['id']}/notes", {"body": "Interested in wholesale."}, sales)
    lead_payload = {"title": "Wholesale inquiry", "customer_id": customer["id"], "assignee_id": me(client, sales)["id"]}
    assert client.post("/api/leads", headers=sales, json={**lead_payload, "assignee_id": me(client, support)["id"]}).status_code == 422
    lead = create(client, "leads", lead_payload, sales)
    lead_url = f"/api/leads/{lead['id']}"
    assert client.get(lead_url, headers=peer).status_code == 404
    assert client.patch(lead_url + "/stage", headers=sales, json={"stage": "converted"}).json()["stage"] == "converted"
    leads = client.get("/api/leads?stage=converted&mine=true&q=wholesale", headers=sales).json()
    assert leads["total"] == 1 and leads["items"][0]["customer_name"] == "Olivia Stone"
    task_payload = {"title": "Follow up", "lead_id": lead["id"], "assignee_id": lead["assignee_id"], "due_date": "2030-01-01"}
    task = create(client, "tasks", task_payload, sales)
    assert client.put(f"/api/tasks/{task['id']}", headers=sales, json={**task_payload, "status": "completed"}).json()["status"] == "completed"
    assert client.get("/api/tasks", headers=peer).json()["total"] == 0
    assert client.get(endpoint, headers=peer).json()["leads"] == []
    assert "leads" not in client.get(endpoint, headers=support).json()
    assert client.get(endpoint, headers=support).json()["interactions"] == []
    assert client.get(endpoint, headers=admin).json()["interactions"][0]["body"] == "Interested in wholesale."
    assert client.put(lead_url, headers=sales, json={**lead_payload, "stage": "converted", "assignee_id": me(client, peer)["id"]}).status_code == 200
    assert client.get(lead_url, headers=sales).status_code == 404
    assert client.get(lead_url, headers=peer).status_code == 200


def test_ticket_comments_history_and_dashboard(client, login):
    support, peer, sales, admin = (login(role) for role in ("support", "other_support", "sales", "admin"))
    customer = create(client, "customers", {"name": "Nina Shah", "email": "nina@example.com"}, support)
    data = {"customer_id": customer["id"], "title": "Missing parcel", "description": "Confirm dispatch.",
            "assignee_id": me(client, support)["id"]}
    ticket = create(client, "tickets", data, support)
    ref = f"tickets/{ticket['id']}"
    assert client.get("/api/" + ref, headers=peer).status_code == 404
    assert client.post("/api/" + ref + "/comments", headers=peer, json={"body": "Hidden"}).status_code == 404
    create(client, ref + "/comments", {"body": "Waiting for the courier."}, support)
    assert client.put("/api/" + ref, headers=support, json={
        **data, "status": "resolved", "priority": "high", "assignee_id": me(client, peer)["id"],
    }).status_code == 200
    assert client.get("/api/" + ref, headers=support).status_code == 404
    detail = client.get("/api/" + ref, headers=peer).json()
    assert detail["comments"][0]["body"] == "Waiting for the courier."
    assert {"created", "status_changed", "assignee_changed", "priority_changed", "comment_added"} <= {
        event["action"] for event in detail["history"]
    }
    assert client.get(f"/api/customers/{customer['id']}", headers=peer).json()["tickets"][0]["id"] == ticket["id"]
    assert "tickets" not in client.get(f"/api/customers/{customer['id']}", headers=sales).json()
    assert client.get("/api/dashboard/support", headers=peer).json()["ticket_statuses"]["resolved"] == 1
    assert client.get("/api/dashboard/admin", headers=admin).json()["tickets"] == 1
    assert client.get("/api/teams", headers=admin).status_code == 200


def test_settings_and_activity(client, login):
    admin = login("admin")
    assert client.get("/api/settings", headers=admin).json()["organization_name"] == "AI Powered CRM"
    response = client.put("/api/settings", headers=admin, json={
        "organization_name": "Northline CRM", "support_email": "support@example.com",
    })
    assert response.status_code == 200
    assert client.get("/api/organization", headers=login("support")).json()["name"] == "Northline CRM"
    log = client.get("/api/activity?size=1", headers=admin).json()
    assert len(log["items"]) == 1 and log["total"] >= 3
