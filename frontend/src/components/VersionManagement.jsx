import { useNavigate } from "react-router-dom"
import { useState, useEffect } from "react"
import logo from "../assets/company-logo.png"

function VersionManagement() {
  const navigate = useNavigate()

  const [frameworks, setFrameworks] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")

  // Fetch frameworks from FastAPI
  useEffect(() => {
    fetch("http://127.0.0.1:8000/frameworks")
      .then((response) => {
        if (!response.ok) {
          throw new Error("Failed to fetch frameworks")
        }

        return response.json()
      })
      .then((data) => {
        setFrameworks(data)
        setLoading(false)
      })
      .catch((error) => {
        console.error(error)
        setError("Unable to load frameworks")
        setLoading(false)
      })
  }, [])

  // Handle status change
  const handleStatusChange = (id, newStatus) => {
    const selectedFramework = frameworks.find(
      (framework) => framework.id === id
    )

    if (!selectedFramework) {
      return
    }

    // Active → Historical validation
    if (
      selectedFramework.status.toLowerCase() === "active" &&
      newStatus === "historical"
    ) {
      const hasNewerActiveVersion = frameworks.some(
        (framework) =>
          framework.name === selectedFramework.name &&
          framework.status.toLowerCase() === "active" &&
          Number(framework.version) > Number(selectedFramework.version)
      )

      if (!hasNewerActiveVersion) {
        alert(
          "This is the latest available version of this framework. It cannot be changed to Historical. Please upload and activate a revised version first."
        )

        return
      }
    }

    // Update frontend state only for now
    setFrameworks((currentFrameworks) =>
      currentFrameworks.map((framework) =>
        framework.id === id
          ? {
              ...framework,
              status: newStatus,
            }
          : framework
      )
    )
  }

  return (
    <main className="version-management-page">

      {/* Company Logo */}

      <img
        src={logo}
        alt="Company Logo"
        className="logo"
      />

      {/* Logout */}

      <button
        className="dashboard-logout"
        onClick={() => navigate("/")}
      >
        Logout
      </button>


      <div className="version-management-content">

        {/* Page Heading */}

        <h1>Version Management</h1>


        {/* Framework List */}

        <div className="framework-list-section">

          <h2>Existing Regulatory Frameworks</h2>


          <table className="framework-table">

            <thead>

              <tr>
                <th>Sl.No</th>
                <th>Framework Name</th>
                <th>Version</th>
                <th>Status</th>
                <th>Manage</th>
              </tr>

            </thead>


            <tbody>

              {/* Loading */}

              {loading && (
                <tr>
                  <td colSpan="5">
                    Loading frameworks...
                  </td>
                </tr>
              )}


              {/* Error */}

              {!loading && error && (
                <tr>
                  <td colSpan="5">
                    {error}
                  </td>
                </tr>
              )}


              {/* Framework Data */}

              {!loading &&
                !error &&
                frameworks.map((framework, index) => (

                  <tr key={framework.id}>

                    <td>
                      {index + 1}
                    </td>


                    <td>
                      {framework.name}
                    </td>


                    <td>
                      {framework.version}
                    </td>


                    <td>
                      {framework.status}
                    </td>


                    <td>

                      <select
                        className="status-select"
                        value={framework.status}
                        onChange={(event) =>
                          handleStatusChange(
                            framework.id,
                            event.target.value
                          )
                        }
                      >

                        <option value="active">
                          Active
                        </option>

                        <option value="historical">
                          Historical
                        </option>

                        <option value="deactivate">
                          Deactivate
                        </option>

                      </select>

                    </td>

                  </tr>

                ))}


              {/* No Frameworks */}

              {!loading &&
                !error &&
                frameworks.length === 0 && (

                  <tr>
                    <td colSpan="5">
                      No regulatory frameworks found.
                    </td>
                  </tr>

                )}

            </tbody>

          </table>

        </div>


        {/* Back Button */}

        <div className="version-management-bottom">

          <button
            className="secondary-button"
            onClick={() => navigate("/admin-dashboard")}
          >
            Back
          </button>

        </div>

      </div>

    </main>
  )
}

export default VersionManagement