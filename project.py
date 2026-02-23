from fastapi import FastAPI, Form, Request, Response, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
import uuid
from fastapi.responses import RedirectResponse, HTMLResponse # Add HTMLResponse here

app = FastAPI()

VALID_USERNAME = "admin"
VALID_PASSWORD = "password"

sessions = {}  

class LoginRequest(BaseModel):
    username: str
    password: str
@app.get("/login", response_class=HTMLResponse) 
async def login_page():
    return """
    <html>
    <body>
        <h1>Login</h1>
        <form action="/login" method="post">
            <label for="username">Username:</label>
            <input type="text" id="username" name="username" required><br>
            <label for="password">Password:</label>
            <input type="password" id="password" name="password" required><br>
            <button type="submit">Login</button>
        </form>
    </body>
    </html>
    """

@app.post("/login")
async def login(response: Response, username: str = Form(...), password: str = Form(...)):
    # Validate credentials
    if username == VALID_USERNAME and password == VALID_PASSWORD:
        
        session_id = str(uuid.uuid4())
        
        sessions[session_id] = username
        
        response.set_cookie(key="session_id", value=session_id, httponly=True)
        
        return RedirectResponse(url="/dashboard", status_code=303)
    else:
        raise HTTPException(status_code=401, detail="Invalid credentials")

@app.get("/dashboard")
async def dashboard(request: Request):
    # Check for valid session cookie
    session_id = request.cookies.get("session_id")
    if session_id and session_id in sessions:
        username = sessions[session_id]
        return f"""
        <html>
        <body>
            <h1>Welcome to the Secure Vault, {username}!</h1>
            <p>This is your dashboard. File manager functionality would go here.</p>
            <a href="/logout">Logout</a>
        </body>
        </html>
        """
    else:
       
        return RedirectResponse(url="/login", status_code=303)

@app.post("/logout")
async def logout(response: Response, request: Request):
    
    session_id = request.cookies.get("session_id")
    if session_id and session_id in sessions:
        del sessions[session_id]
    
    response.delete_cookie("session_id")
    
    return RedirectResponse(url="/login", status_code=303)