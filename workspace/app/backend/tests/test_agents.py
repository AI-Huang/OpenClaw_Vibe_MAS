"""
Tests for Agent CRUD endpoints.
"""

import pytest


AGENT_PAYLOAD = {
    "name": "TestAgent",
    "description": "A test agent",
    "system_prompt": "You are a helpful assistant.",
    "workspace": "/tmp/test",
    "model": "gpt-4",
}


class TestCreateAgent:
    def test_create_agent_success(self, client):
        resp = client.post("/api/agents", json=AGENT_PAYLOAD)
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == AGENT_PAYLOAD["name"]
        assert data["model"] == "gpt-4"
        assert data["status"] == "idle"
        assert "id" in data
        assert "created_at" in data
        assert "updated_at" in data

    def test_create_agent_missing_name(self, client):
        resp = client.post("/api/agents", json={"model": "gpt-4"})
        assert resp.status_code == 422

    def test_create_agent_default_model(self, client):
        resp = client.post("/api/agents", json={"name": "MinimalAgent"})
        assert resp.status_code == 201
        assert resp.json()["model"] == "gpt-4"


class TestGetAgent:
    def test_get_agent_success(self, client):
        # First create
        create_resp = client.post("/api/agents", json=AGENT_PAYLOAD)
        agent_id = create_resp.json()["id"]

        # Then fetch
        resp = client.get(f"/api/agents/{agent_id}")
        assert resp.status_code == 200
        assert resp.json()["id"] == agent_id

    def test_get_agent_not_found(self, client):
        resp = client.get("/api/agents/nonexistent-id")
        assert resp.status_code == 404
        body = resp.json()
        assert "code" in body
        assert body["code"] == 404


class TestListAgents:
    def test_list_agents_empty(self, client):
        resp = client.get("/api/agents")
        assert resp.status_code == 200
        body = resp.json()
        assert "items" in body
        assert "total" in body
        assert "page" in body
        assert "size" in body

    def test_list_agents_pagination(self, client):
        # Create 3 agents
        for i in range(3):
            client.post("/api/agents", json={"name": f"Agent{i}"})

        resp = client.get("/api/agents?page=1&size=2")
        assert resp.status_code == 200
        body = resp.json()
        assert len(body["items"]) <= 2


class TestUpdateAgent:
    def test_update_agent(self, client):
        create_resp = client.post("/api/agents", json=AGENT_PAYLOAD)
        agent_id = create_resp.json()["id"]

        resp = client.put(f"/api/agents/{agent_id}", json={"name": "UpdatedName", "model": "gpt-3.5-turbo"})
        assert resp.status_code == 200
        data = resp.json()
        assert data["name"] == "UpdatedName"
        assert data["model"] == "gpt-3.5-turbo"


class TestDeleteAgent:
    def test_delete_agent(self, client):
        create_resp = client.post("/api/agents", json=AGENT_PAYLOAD)
        agent_id = create_resp.json()["id"]

        del_resp = client.delete(f"/api/agents/{agent_id}")
        assert del_resp.status_code == 204

        get_resp = client.get(f"/api/agents/{agent_id}")
        assert get_resp.status_code == 404

    def test_delete_nonexistent(self, client):
        resp = client.delete("/api/agents/bad-id")
        assert resp.status_code == 404
