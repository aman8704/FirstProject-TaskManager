from fastapi.testclient import TestClient
import pytest
import main

client = TestClient(main.app)   # a fake client that talks to our app without starting a server

@pytest.fixture(autouse=True)
def reset_db():
    main.tasks_db.clear()       # empty the "database"
    main.next_id = 1            # reset the counter

def test_delete_task():
    client.post("/tasks", json={"title": "Delete me"})       # arrange: create a task
    assert client.delete("/tasks/1").status_code == 204      # act + assert: delete works
    assert client.get("/tasks/1").status_code == 404         # assert: it's really gone

