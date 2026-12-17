import base64, hashlib, hmac, json, os, re, secrets, time
from dotenv import load_dotenv

load_dotenv()
# Without SECRET_KEY in .env, a restart signs everyone out.
SECRET = (os.getenv("SECRET_KEY") or secrets.token_hex(32)).encode()

def _sign(body):
    return hmac.new(SECRET, body.encode(), hashlib.sha256).hexdigest()

def create_token(user):
    data = {"role": user["role"], "student_id": user["student_id"], "exp": time.time() + 8 * 3600}
    body = base64.urlsafe_b64encode(json.dumps(data).encode()).decode()
    return f"{body}.{_sign(body)}"

def read_token(header):
    try:
        body, sig = header.removeprefix("Bearer ").split(".")
        if not hmac.compare_digest(sig, _sign(body)):
            return None
        data = json.loads(base64.urlsafe_b64decode(body))
        return data if data["exp"] > time.time() else None
    except Exception:
        return None

PUBLIC = {"/", "/docs", "/openapi.json", "/auth/login", "/auth/register"}

def student_allowed(method, path, sid):
    if method == "POST":
        return path == "/applications/"  # ownership is checked in the route
    if method != "GET":
        return False
    if path in ("/dashboard/stats", "/companies/", "/jobs/", "/students/",
                "/applications/", "/recommendations/", "/ml/dashboard"):
        return True  # personal lists are filtered in the routes
    if re.fullmatch(r"/(companies|jobs)/\d+", path):
        return True
    own = r"/(students|recommendations/eligible|recommendations/student|ml/predict|ml/recommend)/(\d+)"
    m = re.fullmatch(own, path)
    return bool(m and sid and int(m.group(2)) == sid)

def own_rows(request, rows):
    user = request.state.user
    if user["role"] == "admin":
        return rows
    return [r for r in rows if r["student_id"] == user["student_id"]]
