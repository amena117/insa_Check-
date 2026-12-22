import re
from app import create_app

def test_signup_login_dashboard(tmp_path):
    c = create_app({"TESTING": True, "DATABASE": str(tmp_path / "t.db")}).test_client()
    def post(url, **data):
        data["csrf"] = re.search(r'name="csrf" value="(\w+)"', c.get("/signup" if "user_id" not in data else url).text)[1]
        return c.post(url, data=data, follow_redirects=True)
    creds = {"username": "tester", "password": "long-password-1"}
    assert "Account created" in post("/signup", **creds).text
    assert "Your notes" in post("/login", **creds).text
