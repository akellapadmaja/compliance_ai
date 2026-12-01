import { useNavigate } from "react-router-dom"
import { useRef, useState } from "react"
import logo from "../assets/company-logo.png"

function FrameworkUpload() {
  const navigate = useNavigate()
  const fileInputRef = useRef(null)

  const [frameworkName, setFrameworkName] = useState("")
  const [frameworkVersion, setFrameworkVersion] = useState("")
  const [selectedFile, setSelectedFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState("")
  const [requirements, setRequirements] = useState([])
  const [reviewStatus, setReviewStatus] = useState({})

  const acceptedCount = Object.values(reviewStatus).filter(
    (status) => status === "accepted"
  ).length

  const rejectedCount = Object.values(reviewStatus).filter(
    (status) => status === "rejected"
  ).length

  const pendingCount =
    requirements.length - acceptedCount - rejectedCount

  const handleRequirementDecision = (index, decision) => {
    setReviewStatus((current) => ({
      ...current,
      [index]: decision,
    }))
  }

  const handleAcceptAll = () => {
    const newStatus = { ...reviewStatus }

    requirements.forEach((_, index) => {
      newStatus[index] = "accepted"
    })

    setReviewStatus(newStatus)
  }

  const handleRejectAll = () => {
    const newStatus = { ...reviewStatus }

    requirements.forEach((_, index) => {
      newStatus[index] = "rejected"
    })

    setReviewStatus(newStatus)
  }

  const handleAcceptRemaining = () => {
    const newStatus = { ...reviewStatus }

    requirements.forEach((_, index) => {
      if (!newStatus[index]) {
        newStatus[index] = "accepted"
      }
    })

    setReviewStatus(newStatus)
  }

  const handleRejectRemaining = () => {
    const newStatus = { ...reviewStatus }

    requirements.forEach((_, index) => {
      if (!newStatus[index]) {
        newStatus[index] = "rejected"
      }
    })

    setReviewStatus(newStatus)
  }

  const handleReset = () => {
    setReviewStatus({})
  }

  const handlePublish = async () => {
    if (pendingCount > 0) {
      setMessage(
        "Please select Accept or Reject for all requirements before publishing."
      )
      return
    }

    const acceptedRequirements = requirements.filter(
      (_, index) => reviewStatus[index] === "accepted"
    )

    try {
      setMessage("Publishing framework...")

      const response = await fetch(
        "http://127.0.0.1:8000/frameworks/publish",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            name: frameworkName,
            version: frameworkVersion,
            source_document: selectedFile.name,
            requirements: acceptedRequirements,
          }),
        }
      )

      const data = await response.json()

      if (!response.ok || !data.success) {
        throw new Error(
          data.message || "Framework publication failed."
        )
      }

      setMessage(
        `Framework published successfully — ${data.requirement_count} accepted requirements saved to PostgreSQL.`
      )

      alert(
        `Framework ${frameworkName} Version ${frameworkVersion} published successfully.`
      )

      setFrameworkName("")
      setFrameworkVersion("")
      setSelectedFile(null)
      setRequirements([])
      setReviewStatus({})
      setMessage("")

    } catch (error) {
      console.error(error)

      setMessage(
        error.message || "Framework publication failed."
      )
    }
  }

  const handleUpload = async () => {
    if (!frameworkName || !frameworkVersion || !selectedFile) {
      setMessage(
        "Please enter framework name, version, and select a file."
      )
      return
    }

    setUploading(true)
    setMessage(
      "Uploading framework and extracting requirements..."
    )

    try {
      const formData = new FormData()

      formData.append("name", frameworkName)
      formData.append("version", frameworkVersion)
      formData.append("file", selectedFile)

      const response = await fetch(
        "http://127.0.0.1:8000/frameworks/upload",
        {
          method: "POST",
          body: formData,
        }
      )

      const data = await response.json()

      if (!response.ok || !data.success) {
        throw new Error(
          data.message || "Framework upload failed"
        )
      }

      setMessage(
        `Framework uploaded successfully — ${data.requirement_count} requirements extracted.`
      )

      setRequirements(data.requirements || [])
      setReviewStatus({})
    } catch (error) {
      console.error(error)

      setMessage(
        error.message || "Framework upload failed."
      )
    } finally {
      setUploading(false)
    }
  }

  return (
    <main className="framework-upload-page">
      <img
        src={logo}
        alt="Company Logo"
        className="logo"
      />

      <button
        className="dashboard-logout"
        onClick={() => navigate("/")}
      >
        Logout
      </button>

      <div className="framework-upload-content">
        <h1>Upload Regulatory Framework</h1>

        {/* Framework Details */}

        <div className="framework-details">
          {/* Framework Name */}

          <div className="framework-field">
            <label>Framework Name</label>

            <input
              type="text"
              placeholder="Enter framework name"
              value={frameworkName}
              onChange={(event) =>
                setFrameworkName(event.target.value)
              }
            />
          </div>

          {/* Framework Version + Browse */}

          <div className="framework-field">
            <label>Framework Version</label>

            <div className="version-browse-row">
              <input
                type="text"
                placeholder="Version No."
                value={frameworkVersion}
                onChange={(event) =>
                  setFrameworkVersion(event.target.value)
                }
              />

              <button
                type="button"
                className="browse-framework-button"
                onClick={() =>
                  fileInputRef.current.click()
                }
              >
                Browse

                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,.doc,.docx"
                  style={{ display: "none" }}
                  onChange={(event) =>
                    setSelectedFile(
                      event.target.files[0]
                    )
                  }
                />
              </button>
            </div>
          </div>
        </div>

        {/* Upload and Extract */}

        <div className="framework-file-section">
          <button
            className="extract-button"
            onClick={handleUpload}
            disabled={uploading}
          >
            {uploading ? (
                <>
                    <span className="hourglass">⌛︎</span>
                    {" Uploading & Extracting..."}
                </>
            ) : (
                "Upload & Extract Requirements"
            )}
          </button>

          {message && (
            <p className="framework-message">
              {message}
            </p>
          )}
        </div>


                {/* Requirement Review */}

        {requirements.length > 0 && (
          <section className="requirements-section">
            <div className="requirements-header">
              <h2>Review Extracted Requirements</h2>

              <p>
                Pending: {pendingCount} | Accepted: {acceptedCount} | Rejected: {rejectedCount}
              </p>
            </div>

            <div className="bulk-actions">
              {pendingCount === requirements.length ? (
                <>
                  <button onClick={handleAcceptAll}>
                    Accept All
                  </button>

                  <button onClick={handleRejectAll}>
                    Reject All
                  </button>
                </>
              ) : (
                <>
                  <button onClick={handleAcceptRemaining}>
                    Accept Remaining
                  </button>

                  <button onClick={handleRejectRemaining}>
                    Reject Remaining
                  </button>
                </>
              )}

              <button onClick={handleReset}>
                Reset
              </button>
            </div>
          </section>
        )}


                {/* Individual Requirements */}

        {requirements.length > 0 && (
          <div className="requirements-list">
            {requirements.map((requirement, index) => (
              <div
                key={index}
                className="requirement-card"
              >
                <div className="requirement-content">
                  <h3>
                    Clause {requirement.clause_id}
                  </h3>

                  <h4>
                    {requirement.clause_title}
                  </h4>

                  <p>
                    {requirement.requirement}
                  </p>
                </div>

                <div className="requirement-actions">
                    <button
                        className={
                        reviewStatus[index] === "accepted"
                            ? "decision-button accepted"
                            : "decision-button"
                    }
                    onClick={() =>
                      handleRequirementDecision(
                        index,
                        "accepted"
                      )
                    }
                  >
                    Accept
                  </button>

                  <button
                    className={
                      reviewStatus[index] === "rejected"
                        ? "decision-button rejected"
                        : "decision-button"
                    }
                    onClick={() =>
                      handleRequirementDecision(
                        index,
                        "rejected"
                      )
                    }
                  >
                    Reject
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}


        {/* Bottom Actions */}

        <div className="framework-bottom-actions">
            <button
                className="publish-button"
                onClick={handlePublish}
                disabled={
                requirements.length === 0 ||
                pendingCount > 0
                }
            >
                Confirm & Publish
            </button>

            <button
                className="secondary-button"
                onClick={() =>
                navigate("/admin-dashboard")
                }
            >
                Back
            </button>
        </div>
      </div>
    </main>
  )
}

export default FrameworkUpload