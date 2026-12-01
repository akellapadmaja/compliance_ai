import { useNavigate } from "react-router-dom"
import { useEffect, useState } from "react"
import logo from "../assets/company-logo.png"

function AdminDashboard() {
  const navigate = useNavigate()

  const [frameworks, setFrameworks] = useState([])

  useEffect(() => {
    fetch("http://127.0.0.1:8000/frameworks")
      .then((response) => response.json())
      .then((data) => {
        console.log("Frameworks received:", data)
        setFrameworks(data)
      })
      .catch((error) => {
        console.error("Error loading frameworks:", error)
      })
  }, [])

  return (
    <main className="admin-dashboard">

      <img
        src={logo}
        alt="Company Logo"
        className="logo"
      />

      <div className="admin-dashboard-content">

        <h1>Admin Dashboard</h1>

         <button
          className="dashboard-logout"
          onClick={() => navigate("/")}
          >
          Logout
        </button>

        <div className="admin-dashboard-sections">

          <h2>Existing Regulatory Frameworks</h2>

          <table className="framework-table">
            <thead>
              <tr>
                <th>Sl.No.</th>
                <th>Document Name</th>
                <th>Version</th>
                <th>Status</th>
                <th>Manage</th>
              </tr>
            </thead>

            <tbody>
              {frameworks.map((framework, index) => (
                <tr key={framework.id}>
                  <td>{index + 1}</td>
                  <td>{framework.source_document}</td>
                  <td>{framework.version}</td>
                  <td>{framework.status}</td>
                  <td>
                    <select
                      id={`status-${framework.id}`}
                      defaultValue={framework.status.toLowerCase()}
                    >
                      <option value="active">Active</option>
                      <option value="historical">Historical</option>
                      <option value="dismissed">Dismissed</option>
                    </select>

                    <button
                      onClick={async () => {
                        const status = document.getElementById(
                          `status-${framework.id}`
                        ).value

                        const response = await fetch(
                          `http://127.0.0.1:8000/frameworks/${framework.id}/status`,
                          {
                            method: "PATCH",
                            headers: {
                              "Content-Type": "application/json",
                            },
                            body: JSON.stringify({
                              status: status,
                            }),
                          }
                        )

                        const data = await response.json()

                        if (data.success) {
                        alert("Framework status updated successfully.")
                      }
                        else {
                          alert(data.message || "Failed to update status.")
                        }
                      }}
                    >
                      Update
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          <div className="framework-upload-section">

            <h2 style = {{ marginTop: "80px" }}>
              Extract New Framework Requirments
            </h2>

            <button
              onClick={() => navigate("/admin-framework-upload")}
            >
              Upload New Framework →
            </button>

          </div>

        </div>

      </div>

    </main>
  )
}

export default AdminDashboard