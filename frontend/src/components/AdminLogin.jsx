import { useNavigate } from "react-router-dom"
import { useState } from "react"
import logo from "../assets/company-logo.png"

function AdminLogin() {
  const navigate = useNavigate()

  const [username, setUsername] = useState("")
  const [password, setPassword] = useState("")

  return (
    <main className="login-page">

      <img
        src={logo}
        alt="Company Logo"
        className="logo"
      />

      <div className="login-box">
        <h1>Admin Login</h1>

        <input
          type="text"
          placeholder="Username"
          value={username}
          onChange={(event) => setUsername(event.target.value)}
        />

        <input
          type="password"
          placeholder="Password"
          value={password}
          onChange={(event) => setPassword(event.target.value)}
        />

        <button
          onClick={() => {
            if (
              username === "admin" &&
              password === "admin123"
            ) {
              navigate("/admin-dashboard")
            } else {
              alert("Invalid username or password")
            }
          }}
        >
          Login
        </button>

        <button
          className="secondary-button"
          onClick={() => navigate("/")}
        >
          Home
        </button>
      </div>

    </main>
  )
}

export default AdminLogin