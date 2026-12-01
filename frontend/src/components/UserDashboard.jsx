import { useNavigate } from "react-router-dom"
import { useState, useEffect, useRef } from "react"
import logo from "../assets/company-logo.png"
import ComplianceReport from "./ComplianceReport"

function UserDashboard() {
  const navigate = useNavigate()
  const fileInputRef = useRef(null)

  const [frameworks, setFrameworks] = useState([])
  const [selectedFramework, setSelectedFramework] = useState("")
  const [selectedFiles, setSelectedFiles] = useState([])
  const [uploaded, setUploaded] = useState(false)
  const [uploadedDocumentIds, setUploadedDocumentIds] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState("")
  const [uploading, setUploading] = useState(false)
  const [analyzing, setAnalyzing] = useState(false)
  const [analysisStatus, setAnalysisStatus] = useState("")
  const [currentRunId, setCurrentRunId] = useState(null)
  const [complianceResult, setComplianceResult] = useState(null)
  const [previousReports, setPreviousReports] = useState([])
  const [viewingPreviousReport, setViewingPreviousReport] = useState(false)

  const selectedFrameworkDetails = frameworks.find(
    (framework) => framework.id === Number(selectedFramework)
  )

  // Fetch active frameworks from FastAPI
  useEffect(() => {
    fetch("http://127.0.0.1:8000/frameworks")
      .then((response) => {
        if (!response.ok) {
          throw new Error("Failed to fetch frameworks")
        }

        return response.json()
      })
      .then((data) => {
        const activeFrameworks = data.filter(
          (framework) =>
            framework.status.toLowerCase() === "active"
        )

        setFrameworks(activeFrameworks)
        setLoading(false)
      })
      .catch((error) => {
        console.error(error)
        setError("Unable to load frameworks")
        setLoading(false)
      })
  }, [])


useEffect(() => {
  fetch("http://127.0.0.1:8000/compliance/reports")
    .then((response) => {
      if (!response.ok) {
        throw new Error("Failed to fetch previous reports")
      }

      return response.json()
    })
    .then((data) => {
      setPreviousReports(data)
    })
    .catch((error) => {
      console.error("Previous reports fetch failed:", error)
    })
}, [])


  const handleFileChange = (event) => {
    setSelectedFiles(Array.from(event.target.files))
    setUploaded(false)
    setUploadedDocumentIds([])
    setError("")
  }

    const handleUpload = async () => {
      if (
        !selectedFramework ||
        selectedFiles.length === 0
      ) {
        return
      }

    setUploading(true)
    setUploaded(false)
    setUploadedDocumentIds([])
    setError("")

    const uploadedIds = []

    try {
      for (const file of selectedFiles) {
        const formData = new FormData()

        formData.append("file", file)

        const response = await fetch(
          "http://127.0.0.1:8000/documents/upload",
          {
            method: "POST",
            body: formData,
          }
        )

        if (!response.ok) {
          throw new Error(
            `Upload failed for ${file.name}`
          )
        }

        const result = await response.json()

        console.log(`Uploaded ${file.name}:`, result)

        uploadedIds.push(result.id)
      }

      setUploadedDocumentIds(uploadedIds)
      setUploaded(true)
      setError("")

      alert(
        `${uploadedIds.length} organization document(s) uploaded successfully.`
      )

    } catch (error) {
      console.error(error)

      setError(
        error.message ||
        "Document upload failed"
      )

    } finally {
      setUploading(false)
    }
  }


  const handleCancelAnalysis = async () => {
    if (!currentRunId) {
      return
    }

    try {
      await fetch(
        `http://127.0.0.1:8000/compliance/cancel/${currentRunId}`,
        {
          method: "POST",
        }
      )

      setAnalysisStatus("Cancelling compliance analysis...")
      setCurrentRunId(null)
    } catch (error) {
      console.error(error)
      setError("Failed to cancel analysis")
    }
  }


  const handleAnalysis = async () => {
    if (!selectedFramework || !uploaded) {
      return
    }

    const runIdResponse = await fetch(
      `http://127.0.0.1:8000/compliance/run-id?framework_id=${Number(selectedFramework)}&document_ids=${uploadedDocumentIds.join(",")}`
    )

    const runIdData = await runIdResponse.json()

    setCurrentRunId(runIdData.run_id)

    if (!runIdResponse.ok || !runIdData.success) {
      setError(
        runIdData.message ||
        "Unable to determine compliance analysis run"
      )
      return
    }

    const runId = runIdData.run_id

    const statusInterval = setInterval(async () => {
      try {
        const response = await fetch(
          `http://127.0.0.1:8000/compliance/status/${runId}`
        )

        const statusData = await response.json()

        if (statusData.message) {
          setAnalysisStatus((currentMessage) => {
            if (currentMessage === statusData.message) {
              return currentMessage
            }

            return statusData.message
          })
        }

        if (
          statusData.status === "Completed" ||
          statusData.status === "Cancelled"
        ) {
          clearInterval(statusInterval)
        }
      } catch (error) {
        console.error("Status polling failed:", error)
      }
    }, 1000)

    setAnalyzing(true)
    setError("")

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/compliance/analyze",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            framework_id: Number(selectedFramework),
            document_ids: uploadedDocumentIds,
          }),
        }
      )

      const data = await response.json()

      if (data.cancelled) {
        setAnalyzing(false)
        setAnalysisStatus("Compliance analysis cancelled.")
        return
      }

      if (!response.ok || !data.success) {
        throw new Error(
          data.message ||
          "Compliance analysis failed"
        )
      }

      console.log("Compliance analysis result:", data)

      setComplianceResult(data)

      sessionStorage.setItem(
        "complianceResult",
        JSON.stringify(data)
      )

      alert(
        "Compliance analysis completed successfully."
      )

    } catch (error) {
      console.error(error)

      setError(
        error.message ||
        "Compliance analysis failed"
      )

    } finally {
      setAnalyzing(false)
    }
  }

  const handleViewReport = async (analysisId) => {
    try {
      const response = await fetch(
        `http://127.0.0.1:8000/compliance/reports/${analysisId}`
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || "Failed to load compliance report"
        )
      }

      const formattedReport = {
        framework: data.framework,
        documents: data.documents,
        created_at: data.created_at,
        total_requirements: data.total_requirements,
        results: data.results.map((item) => ({
          clause_id: item.clause_id,
          requirement: item.requirement,
          result: {
            status: item.status,
            reason: item.reason,
          },
        })),
      }

      setComplianceResult(formattedReport)
      setViewingPreviousReport(true)

    } catch (error) {
      console.error(error)
      setError(
        error.message || "Failed to load compliance report"
      )
    }
  }

  return (
    <main className="user-dashboard">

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


      <div className="user-dashboard-content">

        <h1>User Dashboard</h1>


        <div className="workflow-row">

          {/* Framework Selection */}

          <div className="framework-section">

            <h2>Select Framework for Analysis</h2>

            {loading && (
              <p>Loading frameworks...</p>
            )}

            {!loading && error && (
              <p>{error}</p>
            )}

            {!loading && !error && (
              <select
                className="framework-select"
                value={selectedFramework}
                onChange={(event) => {
                  setSelectedFramework(event.target.value)
                  setSelectedFiles([])
                  setUploaded(false)
                  setUploadedDocumentIds([])
                  setComplianceResult(null)
                  setAnalysisStatus("")
                  setError("")

                  if (fileInputRef.current) {
                    fileInputRef.current.value = ""
                  }
                }}
              >

                <option value="">
                  Please select a framework
                </option>

                {frameworks.map((framework) => (
                  <option
                    key={framework.id}
                    value={framework.id}
                  >
                    {framework.name} - Version {framework.version}
                  </option>
                ))}

              </select>
            )}

            {selectedFrameworkDetails && (
              <p className="framework-message">
                Framework loaded successfully —{" "}
                {selectedFrameworkDetails.requirement_count} requirements.
              </p>
            )}

          </div>


          {/* Document Upload */}

          <div className="document-section">

            <h2>
              Upload Policy / Organization Documents
            </h2>

            <div className="upload-row">

              <label className="browse-files-button">
                Browse Files

                <input
                  type="file"
                  accept=".pdf,.doc,.docx"
                  multiple
                  onChange={handleFileChange}
                />

              </label>


              <button
                className="upload-documents-button"
                onClick={handleUpload}
                disabled={
                  !selectedFramework ||
                  selectedFiles.length === 0 ||
                  uploading ||
                  uploaded
                }
              >
                {uploading
                  ? "Uploading..."
                  : uploaded
                  ? "Uploaded ✓"
                  : "Upload Doc/s"}
              </button>

            </div>

            {error && (
              <p className="upload-error">
                {error}
              </p>
            )}


            {selectedFiles.length > 0 && (
              <div className="selected-documents">

                <h3>Selected Documents</h3>

                {selectedFiles.map((file, index) => (
                  <div
                    className="selected-document"
                    key={index}
                  >
                    • {file.name}
                  </div>
                ))}

              </div>
            )}

          </div>

        </div>


        {/* Compliance Analysis */}

        <button
          className="analysis-button"
          disabled={!uploaded || analyzing}
          onClick={handleAnalysis}
        >
          {analyzing
            ? "Running Compliance Analysis..."
            : "Run Compliance Analysis"}
        </button>

        {analyzing && (
          <button
            className="cancel-analysis-button"
            onClick={handleCancelAnalysis}
            style={{ marginTop: "25px" }}
          >
            Cancel Analysis
          </button>
        )}

        {analysisStatus && (
          <div className="analysis-status">
            {analysisStatus === "All organization documents indexed successfully." && "✓ "}
            {analysisStatus.startsWith("Analyzing") && (
              <span className="hourglass">⌛︎</span>
            )}
            {analysisStatus}
          </div>
        )}

        {viewingPreviousReport && (
          <button
            onClick={() => {
              setViewingPreviousReport(false)
              setComplianceResult(null)
            }}
            style={{ marginTop: "25px" }}
          >
            ← Back to User Dashboard
          </button>
        )}

        <ComplianceReport
          complianceResult={complianceResult}
        />

        {previousReports.length > 0 && (
          <div className="previous-reports">

            <h2>Previous Compliance Reports</h2>

            <table className="reports-table">

              <thead>
                <tr>
                  <th>Report</th>
                  <th>Framework</th>
                  <th>Version</th>
                  <th>Analysis Date</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>

              <tbody>
                {previousReports.map((report) => (
                  <tr key={report.id}>

                    <td>#{report.id}</td>

                    <td>
                      {report.framework.name}
                    </td>

                    <td>
                      {report.framework.version}
                    </td>

                    <td>
                      {new Date(
                        report.created_at
                      ).toLocaleString()}
                    </td>

                    <td>
                      {report.status}
                    </td>

                    <td>
                      <button
                        onClick={() => handleViewReport(report.id)}
                      >
                        View
                      </button>
                    </td>

                  </tr>
                ))}
              </tbody>

            </table>

          </div>
        )}

      </div>

    </main>
  )
}

export default UserDashboard
