import { useNavigate } from "react-router-dom"
import logo from "../assets/company-logo.png"

function Dashboard() {
    const navigate = useNavigate()

    return (
        <main className="dashboard">

            <img src={logo} alt="Company Logo" className="logo" />

            <h1>Compliance AI</h1>

            <h2>
                Automated regulatory compliance analysis - powered by AI, backed by evidence
            </h2>

            <div className="login-options">
                <button onClick={() => navigate("/login")}>
                    Login
                </button>
            </div>
        </main>
    )
}

export default Dashboard