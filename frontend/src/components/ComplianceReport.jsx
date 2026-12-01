import { useState } from "react"

function ComplianceReport({ complianceResult }) {
  const [selectedEvidence, setSelectedEvidence] = useState(null)
  const [filter, setFilter] = useState("All")

  if (!complianceResult) {
    return null
  }

  const results = complianceResult.results || []

  const counts = {
    All: complianceResult.total_requirements || results.length,
    Compliant: 0,
    "Partially Compliant": 0,
    "Non-Compliant": 0,
    "Insufficient Evidence": 0,
    "Not Applicable": 0,
  }

  results.forEach((item) => {
    const status = item.result?.status

    if (counts[status] !== undefined) {
      counts[status]++
    }
  })

  const filteredResults =
    filter === "All"
      ? results
      : results.filter(
          (item) => item.result?.status === filter
        )

  return (
    <div className="compliance-report">

      <h2>
        Compliance Report —{" "}
        {complianceResult.framework?.name}{" "}
        (Version {complianceResult.framework?.version})
      </h2>

      {/* SUMMARY */}

      <section className="compliance-summary">

        <h3>Summary</h3>

        <div className="summary-grid">

          <div className="summary-card">
            <span>Total Requirements</span>
            <strong>{counts.All}</strong>
          </div>

          <div className="summary-card">
            <span>Compliant</span>
            <strong>{counts.Compliant}</strong>
          </div>

          <div className="summary-card">
            <span>Partially Compliant</span>
            <strong>{counts["Partially Compliant"]}</strong>
          </div>

          <div className="summary-card">
            <span>Non-Compliant</span>
            <strong>{counts["Non-Compliant"]}</strong>
          </div>

          <div className="summary-card">
            <span>Insufficient Evidence</span>
            <strong>{counts["Insufficient Evidence"]}</strong>
          </div>

          <div className="summary-card">
            <span>Not Applicable</span>
            <strong>{counts["Not Applicable"]}</strong>
          </div>

        </div>

      </section>

      {complianceResult.documents &&
        complianceResult.documents.length > 0 && (
            <div className="report-meta">

            <div className="report-documents">

                <h3>Organization Documents Used</h3>

                {complianceResult.documents.map((document) => (
                <div
                    className="report-document"
                    key={document.id}
                >
                    ✓ {document.filename}
                </div>
                ))}

            </div>

            {complianceResult.created_at && (
                <div className="report-analysis-date">
                <strong>Analysis Date:</strong>{" "}
                {new Date(
                    complianceResult.created_at
                ).toLocaleString()}
                </div>
            )}

            </div>
        )}

        {/* DETAILED RESULTS */}

        <section className="compliance-details">

        <h3>Detailed Results</h3>

        <div className="report-filters">

          {[
            "All",
            "Compliant",
            "Partially Compliant",
            "Non-Compliant",
            "Insufficient Evidence",
            "Not Applicable",
          ].map((status) => (

            <button
              key={status}
              className={
                filter === status
                  ? "filter-button active"
                  : "filter-button"
              }
              onClick={() => setFilter(status)}
            >
              {status} ({counts[status]})
            </button>

          ))}

        </div>

        {filteredResults.map((item, index) => {

          const result = item.result || {}
          const evidence = result.matched_evidence || []

          return (
            <div
              className="result-card"
              key={`${item.clause_id}-${index}`}
            >

              <div className="result-header">

                <strong>
                  {index + 1}. Clause {item.clause_id}
                </strong>

                <span className="status">
                  {result.status}
                </span>

              </div>

              <p>
                <strong>Requirement:</strong>{" "}
                {item.requirement}
              </p>

              <p>
                <strong>Status:</strong>{" "}
                {result.status}
              </p>

              <p>
                <strong>Reason:</strong>{" "}
                {result.reason}
              </p>

              {evidence.length > 0 && (
                <div className="matched-evidence">

                  <strong>Matched Evidence</strong>

                  {evidence.map((ev, evidenceIndex) => (

                    <div
                      className="evidence-item"
                      key={evidenceIndex}
                    >

                      <div className="evidence-document">
                        {ev.document}
                        </div>

                        <button
                            className="evidence-link"
                            onClick={() =>
                                setSelectedEvidence(ev)
                            }
                        >
                            View Evidence
                        </button>
                    </div>

                  ))}

                </div>
              )}

            </div>
          )
        })}

      </section>

      {/* RIGHT-SIDE EVIDENCE PANEL */}

      {selectedEvidence && (

        <div className="evidence-panel">

          <div className="evidence-panel-header">

            <h3>Evidence</h3>

            <button
              className="evidence-close"
              onClick={() => setSelectedEvidence(null)}
            >
              ×
            </button>

          </div>

          <div className="evidence-panel-content">

            <p>
              <strong>Document</strong>
            </p>

            <p>{selectedEvidence.document}</p>

            <p>
              <strong>Chunk ID</strong>
            </p>

            <p>{selectedEvidence.chunk_id}</p>

            <p>
              <strong>Source Reference</strong>
            </p>

            <p>{selectedEvidence.source_reference}</p>

            <p>
              <strong>Evidence Context</strong>
            </p>

            <div className="evidence-context">
              {selectedEvidence.text}
            </div>

          </div>

        </div>

      )}

    </div>
  )
}

export default ComplianceReport
