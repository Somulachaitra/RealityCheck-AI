import { useState } from "react";
import "./App.css";

function App() {
  // =========================================
  // STATE
  // =========================================

  const [claim, setClaim] = useState("");
  const [evidence, setEvidence] = useState("");
  const [result, setResult] = useState(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [selectedFile, setSelectedFile] = useState(null);

  // PDF claim extraction
  const [claims, setClaims] = useState([]);
  const [extractingClaims, setExtractingClaims] = useState(false);

  // Document analysis
  const [documentResults, setDocumentResults] = useState([]);
  const [analyzingDocument, setAnalyzingDocument] = useState(false);

  // =========================================
  // DOCUMENT SUMMARY
  // =========================================

  const documentSummary = {
    total: documentResults.length,

    contradicted: documentResults.filter(
      (item) => item.status === "contradicted"
    ).length,

    supported: documentResults.filter(
      (item) => item.status === "consistent"
    ).length,

    partiallySupported: documentResults.filter(
      (item) => item.status === "partially_supported"
    ).length,

    uncertain: documentResults.filter(
      (item) => item.status === "uncertain"
    ).length,
  };

  // =========================================
  // SINGLE CLAIM ANALYSIS
  // =========================================

  const handleAnalyze = async () => {
    if (!claim.trim() || !evidence.trim()) {
      setError("Please enter both a claim and evidence.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/analyze",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            claim,
            evidence,
          }),
        }
      );

      if (!response.ok) {
        let message = "The analysis request failed.";

        try {
          const errorData = await response.json();
          message = errorData.detail || message;
        } catch {
          // Keep default error message.
        }

        throw new Error(message);
      }

      const data = await response.json();

      setResult(data);
    } catch (error) {
      setError(
        error.message ||
          "Unable to connect to RealityCheck backend. Make sure FastAPI is running."
      );
    } finally {
      setLoading(false);
    }
  };

  // =========================================
  // PDF UPLOAD + TEXT + CLAIM EXTRACTION
  // =========================================

  const handleFileChange = async (event) => {
    const file = event.target.files?.[0];

    if (!file) {
      return;
    }

    const isPdf =
      file.type === "application/pdf" ||
      file.name.toLowerCase().endsWith(".pdf");

    if (!isPdf) {
      setSelectedFile(null);
      setError("Please select a PDF file.");
      return;
    }

    // Reset previous analysis
    setSelectedFile(file);
    setError("");
    setResult(null);
    setClaims([]);
    setClaim("");
    setDocumentResults([]);

    setLoading(true);

    try {
      // =====================================
      // 1. Upload PDF and extract text
      // =====================================

      const formData = new FormData();

      formData.append("file", file);

      const pdfResponse = await fetch(
        "http://127.0.0.1:8000/extract-pdf",
        {
          method: "POST",
          body: formData,
        }
      );

      if (!pdfResponse.ok) {
        let message = "PDF extraction failed.";

        try {
          const errorData = await pdfResponse.json();
          message = errorData.detail || message;
        } catch {
          // Keep default error message.
        }

        throw new Error(message);
      }

      const pdfData = await pdfResponse.json();

      // Put extracted text into Evidence box
      setEvidence(pdfData.text);

      // =====================================
      // 2. Extract claims from the text
      // =====================================

      setExtractingClaims(true);

      const claimsResponse = await fetch(
        "http://127.0.0.1:8000/extract-claims",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            text: pdfData.text,
          }),
        }
      );

      if (!claimsResponse.ok) {
        let message = "Claim extraction failed.";

        try {
          const errorData = await claimsResponse.json();
          message = errorData.detail || message;
        } catch {
          // Keep default error message.
        }

        throw new Error(message);
      }

      const claimsData = await claimsResponse.json();

      setClaims(claimsData.claims || []);
    } catch (error) {
      setError(
        error.message ||
          "Unable to process the PDF."
      );
    } finally {
      setLoading(false);
      setExtractingClaims(false);
    }
  };

  // =========================================
  // ANALYZE ENTIRE DOCUMENT
  // =========================================

  const handleAnalyzeDocument = async () => {
    if (!evidence.trim()) {
      setError(
        "Upload a PDF before analyzing the document."
      );
      return;
    }

    setError("");
    setResult(null);
    setDocumentResults([]);
    setAnalyzingDocument(true);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/analyze-document",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            text: evidence,
          }),
        }
      );

      if (!response.ok) {
        let message = "Document analysis failed.";

        try {
          const errorData = await response.json();
          message = errorData.detail || message;
        } catch {
          // Keep default error message.
        }

        throw new Error(message);
      }

      const data = await response.json();

      setDocumentResults(data.claims || []);
    } catch (error) {
      setError(
        error.message ||
          "Unable to analyze the document."
      );
    } finally {
      setAnalyzingDocument(false);
    }
  };

  // =========================================
  // SCROLL
  // =========================================

  const scrollToAnalyzer = () => {
    document
      .getElementById("analyzer")
      ?.scrollIntoView({
        behavior: "smooth",
      });
  };

  // =========================================
  // RENDER
  // =========================================

  return (
    <div className="app">

      {/* =====================================
          NAVIGATION
      ====================================== */}

      <nav className="navbar">
        <div className="brand">
          <div className="brand-mark">R</div>

          <span>RealityCheck</span>

          <span className="brand-ai">
            AI
          </span>
        </div>

        <div className="nav-links">
          <a href="#how-it-works">
            How it works
          </a>

          <a href="#about">
            About
          </a>
        </div>

        <button
          type="button"
          className="nav-button"
          onClick={scrollToAnalyzer}
        >
          Start Analysis
        </button>
      </nav>

      <main>

        {/* =====================================
            HERO
        ====================================== */}

        <section className="hero">

          <div className="hero-badge">
            <span className="status-dot"></span>
            Evidence intelligence for the AI era
          </div>

          <h1>
            Don't just trust an answer.
            <span>
              Check the reasoning.
            </span>
          </h1>

          <p className="hero-description">
            RealityCheck AI analyzes claims against
            evidence, detects contradictions and
            numerical inconsistencies, and explains
            where the evidence does — and doesn't —
            support the claim.
          </p>

          <button
            type="button"
            className="hero-button"
            onClick={scrollToAnalyzer}
          >
            Analyze a claim
            <span>→</span>
          </button>

          <div className="hero-stats">

            <div>
              <strong>AI</strong>
              <span>Reasoning</span>
            </div>

            <div>
              <strong>Evidence</strong>
              <span>Validation</span>
            </div>

            <div>
              <strong>Python</strong>
              <span>Verification</span>
            </div>

          </div>
        </section>

        {/* =====================================
            ANALYZER
        ====================================== */}

        <section
          className="analyzer-section"
          id="analyzer"
        >

          <div className="section-heading">

            <div>
              <span className="eyebrow">
                ANALYSIS WORKSPACE
              </span>

              <h2>
                Put a claim to the test.
              </h2>
            </div>

            <span className="workspace-status">
              ● Local AI engine
            </span>

          </div>

          <div className="workspace">

            {/* =================================
                LEFT SIDE
            ================================== */}

            <div className="input-column">

              {/* Claim */}

              <label htmlFor="claim-input">
                Claim
              </label>

              <div className="input-card">

                <textarea
                  id="claim-input"
                  value={claim}
                  onChange={(event) =>
                    setClaim(event.target.value)
                  }
                  placeholder="Enter the statement you want to verify..."
                />

                <div className="input-footer">
                  <span>
                    {claim.length} characters
                  </span>
                </div>

              </div>

              {/* Evidence */}

              <label htmlFor="evidence-input">
                Evidence
              </label>

              <div className="input-card evidence-card">

                <textarea
                  id="evidence-input"
                  value={evidence}
                  onChange={(event) =>
                    setEvidence(event.target.value)
                  }
                  placeholder="Paste the study, article, report, or evidence supporting the claim..."
                />

                <div className="input-footer">

                  <span>
                    {evidence.length} characters
                  </span>

                  <label className="upload-button">
                    + Upload PDF

                    <input
                      type="file"
                      accept=".pdf,application/pdf"
                      onChange={handleFileChange}
                    />
                  </label>

                </div>
              </div>

              {/* Selected PDF */}

              {selectedFile && (
                <div className="selected-file">

                  <span>
                    PDF selected:
                  </span>

                  <strong>
                    {selectedFile.name}
                  </strong>

                </div>
              )}

              {/* Claim extraction status */}

              {extractingClaims && (
  <div className="pdf-status">
    <span className="mini-loader"></span>
    <div>
      <strong>Reading your document</strong>
      <p>
        Extracting important claims from the PDF...
      </p>
    </div>
  </div>
)}

              {/* =================================
                  EXTRACTED CLAIMS
              ================================== */}

              {claims.length > 0 && (
                <div className="claims-panel">

                  <div className="claims-panel-header">

                    <div>
                      <span className="eyebrow">
                        EXTRACTED CLAIMS
                      </span>

                      <h4>
                        Select a claim to analyze
                      </h4>
                    </div>

                    <span className="claims-count">
                      {claims.length}
                    </span>

                  </div>

                  <div className="claims-list">

                    {claims.map(
                      (item, index) => (
                        <button
                          type="button"
                          className={`claim-option ${
                            claim === item
                              ? "selected"
                              : ""
                          }`}
                          key={`${item}-${index}`}
                          onClick={() => {
                            setClaim(item);
                            setResult(null);
                            setDocumentResults([]);
                            setError("");
                          }}
                        >

                          <span className="claim-number">
                            {index + 1}
                          </span>

                          <span className="claim-text">
                            {item}
                          </span>

                        </button>
                      )
                    )}

                  </div>
                </div>
              )}

              {/* =================================
                  ANALYZE ENTIRE DOCUMENT
              ================================== */}

              {claims.length > 0 && (
                <button
                  type="button"
                  className="document-analyze-button"
                  onClick={handleAnalyzeDocument}
                  disabled={analyzingDocument}
                >
                  {analyzingDocument
  ? "Analyzing all claims..."
  : "Analyze entire document"}

                 {analyzingDocument ? (
  <span className="button-loader"></span>
) : (
  <span>→</span>
)}
                  
                </button>
              )}

              {/* =================================
                  DOCUMENT REPORT
              ================================== */}

              {documentResults.length > 0 && (
                <div className="document-report">

                  <div className="document-report-header">

                    <div>
                      <span className="eyebrow">
                        DOCUMENT REPORT
                      </span>

                      <h3>
                        Claim-by-claim analysis
                      </h3>
                    </div>

                    <span className="claims-count">
                      {documentResults.length}
                    </span>

                  </div>

                  <div className="document-results-list">

                    {documentResults.map(
                      (item, index) => (
                        <div
                          className="document-result-card"
                          key={`${item.claim}-${index}`}
                        >

                          <div className="document-result-top">

                            <span className="claim-number">
                              {index + 1}
                            </span>

                            <span
                              className={`document-status ${
                                item.status ||
                                "uncertain"
                              }`}
                            >
                             {item.status === "contradicted"
  ? "Contradicted"
  : item.status === "consistent"
  ? "Supported"
  : item.status === "partially_supported"
  ? "Partially Supported"
  : "Uncertain"}
                            </span>

                          </div>

                          <p className="document-claim">
                            {item.claim}
                          </p>

                          {item.validation && (
                            <div className="document-metrics">

                              <span>
                                Claimed:{" "}
                                {item.validation
                                  .claimed_percentage ??
                                  "—"}

                                {item.validation
                                  .claimed_percentage !=
                                null
                                  ? "%"
                                  : ""}
                              </span>

                              <span>
                                Calculated:{" "}
                                {item.validation
                                  .actual_percentage ??
                                  "—"}

                                {item.validation
                                  .actual_percentage !=
                                null
                                  ? "%"
                                  : ""}
                              </span>

                              <span>
                                Gap:{" "}
                                {item.validation
                                  .difference ??
                                  "—"}
                              </span>

                            </div>
                          )}

                          {item.validation
                            ?.message && (
                            <p className="document-message">
                              {
                                item.validation
                                  .message
                              }
                            </p>
                          )}

                          {item.support && (
  <div className="document-support">
    <span>Semantic evidence:</span>
    <strong>
      {item.support.replaceAll("_", " ")}
    </strong>
  </div>
)}

                          {item.error && (
                            <p className="document-message">
                              {item.error}
                            </p>
                          )}

                        </div>
                      )
                    )}

                  </div>
                </div>
              )}

              {/* Error */}

              {error && (
                <div className="inline-error">
                  {error}
                </div>
              )}

              {/* Single claim analyze */}

              <button
                type="button"
                className="analyze-button"
                onClick={handleAnalyze}
                disabled={loading}
              >

                {loading
                  ? "Analyzing..."
                  : "Analyze claim"}

                {!loading && (
                  <span>→</span>
                )}

              </button>

            </div>

            {/* =================================
                RIGHT SIDE
            ================================== */}

            <div className="preview-column">

              <div className="preview-header">
                <span>
                  {documentResults.length > 0
                    ? "DOCUMENT SUMMARY"
                    : "ANALYSIS RESULT"}
                </span>
              </div>

              {/* =================================
                  DOCUMENT SUMMARY
              ================================== */}

              {documentResults.length > 0 ? (

                <div className="document-summary">

                  <div className="summary-hero">

                    <span className="eyebrow">
                      CLAIM ANALYSIS
                    </span>

                    <h3>
                      {documentSummary.total} Claims
                      Analyzed
                    </h3>

                    <p>
                      RealityCheck evaluated the
                      claims extracted from the
                      uploaded document.
                    </p>

                  </div>

                  <div className="summary-grid">

                    <div className="summary-card contradicted-card">

                      <span>❌</span>

                      <strong>
                        {documentSummary.contradicted}
                      </strong>

                      <small>
                        Contradicted
                      </small>

                    </div>

                    <div className="summary-card supported-card">

                      <span>✓</span>

                      <strong>
                        {documentSummary.supported}
                      </strong>

                      <small>
                        Supported
                      </small>

                    </div>

                    <div className="summary-card partial-card">

                      <span>⚠</span>

                      <strong>
                        {documentSummary.partiallySupported}
                      </strong>

                      <small>
                        Partial
                      </small>

                    </div>

                    <div className="summary-card uncertain-card">

                      <span>?</span>

                      <strong>
                        {documentSummary.uncertain}
                      </strong>

                      <small>
                        Uncertain
                      </small>

                    </div>

                  </div>

                  {/* Overall assessment */}

                  <div className="overall-assessment">

                    <span className="eyebrow">
                      OVERALL ASSESSMENT
                    </span>

                    {documentSummary.contradicted > 0 ? (
                      <>
                        <h3 className="assessment-warning">
                          ⚠ Mixed evidence
                        </h3>

                        <p>
                          The document contains claims
                          that conflict with the
                          supplied evidence and require
                          further verification.
                        </p>
                      </>
                    ) : documentSummary.uncertain > 0 ? (
                      <>
                        <h3 className="assessment-neutral">
                          ? Requires review
                        </h3>

                        <p>
                          Some claims could not be
                          independently validated from
                          the supplied evidence.
                        </p>
                      </>
                    ) : documentSummary.partiallySupported > 0 ? (
                      <>
                        <h3 className="assessment-neutral">
                          ⚠ Partially supported
                        </h3>

                        <p>
                          Some claims are only partially
                          supported by the supplied
                          evidence.
                        </p>
                      </>
                    ) : (
                      <>
                        <h3 className="assessment-positive">
                          ✓ Evidence aligned
                        </h3>

                        <p>
                          The analyzed claims are broadly
                          consistent with the supplied
                          evidence.
                        </p>
                      </>
                    )}

                  </div>

                  {/* Summary breakdown */}

                  <div className="summary-breakdown">

                    <div>
                      <span>
                        Contradicted
                      </span>

                      <strong>
                        {documentSummary.contradicted}
                      </strong>
                    </div>

                    <div>
                      <span>
                        Supported
                      </span>

                      <strong>
                        {documentSummary.supported}
                      </strong>
                    </div>

                    <div>
                      <span>
                        Partially supported
                      </span>

                      <strong>
                        {documentSummary.partiallySupported}
                      </strong>
                    </div>

                    <div>
                      <span>
                        Uncertain
                      </span>

                      <strong>
                        {documentSummary.uncertain}
                      </strong>
                    </div>

                  </div>

                </div>

              ) : loading ? (

                /* =================================
                    SINGLE CLAIM LOADING
                ================================== */

                <div className="analysis-state">

                  <div className="loader"></div>

                  <h3>
                    Analyzing evidence...
                  </h3>

                  <p>
                    RealityCheck is extracting
                    facts and checking the claim.
                  </p>

                </div>

              ) : result ? (

                /* =================================
                    SINGLE CLAIM RESULT
                ================================== */

                <>

                  <div className="preview-result">

                    <div className="result-label">

                      <span className="result-icon">

                        {result.validation
                          ?.status ===
                        "contradicted"
                          ? "!"
                          : "✓"}

                      </span>

                      Analysis result

                    </div>

                    <h3
                      className={
                        result.validation
                          ?.status ===
                        "contradicted"
                          ? "danger-result"
                          : "success-result"
                      }
                    >
                      {result.validation
                        ?.status
                        ?.replaceAll(
                          "_",
                          " "
                        )}
                    </h3>

                    <p>
                      {result.validation
                        ?.message}
                    </p>

                    <div className="metric-grid">

                      <div className="metric">

                        <span>
                          Claimed
                        </span>

                        <strong>
                          {result.validation
                            ?.claimed_percentage ??
                            "—"}

                          {result.validation
                            ?.claimed_percentage !=
                          null
                            ? "%"
                            : ""}
                        </strong>

                      </div>

                      <div className="metric">

                        <span>
                          Calculated
                        </span>

                        <strong>
                          {result.validation
                            ?.actual_percentage ??
                            "—"}

                          {result.validation
                            ?.actual_percentage !=
                          null
                            ? "%"
                            : ""}
                        </strong>

                      </div>

                      <div className="metric">

                        <span>
                          Gap
                        </span>

                        <strong>
                          {result.validation
                            ?.difference ??
                            "—"}
                        </strong>

                      </div>

                    </div>

                  </div>

                  {/* Processing signals */}

                  <div className="signal-list">

                    <div>
                      <span className="signal-dot green"></span>
                      Fact extraction

                      <strong>
                        Complete
                      </strong>
                    </div>

                    <div>
                      <span className="signal-dot purple"></span>
                      Numerical validation

                      <strong>
                        Complete
                      </strong>
                    </div>

                    <div>
                      <span className="signal-dot blue"></span>
                      Evidence analysis

                      <strong>
                        Complete
                      </strong>
                    </div>

                  </div>

                  {/* Claim support */}

                  <div className="support-status">

                    <div>

                      <span className="eyebrow">
                        CLAIM SUPPORT
                      </span>

                      <p>
                        Does the evidence actually
                        support the claim?
                      </p>

                    </div>

                    <strong
                      className={`support-${
                        result.evidence_analysis
                          ?.claim_support ||
                        "not_enough_evidence"
                      }`}
                    >
                      {result.evidence_analysis
                        ?.claim_support
                        ?.replaceAll(
                          "_",
                          " "
                        ) ||
                        "not enough evidence"}
                    </strong>

                  </div>

                  {/* Evidence Boundary */}

                  <div className="evidence-panel">

                    <div className="evidence-panel-header">

                      <div>

                        <span className="eyebrow">
                          EVIDENCE BOUNDARY
                        </span>

                        <h4 className="boundary-title">
                          What the evidence actually
                          supports
                        </h4>

                      </div>

                      <span className="quality-badge">
                        {result.evidence_analysis
                          ?.evidence_quality ||
                          "unknown"}
                      </span>

                    </div>

                    {/* Explicit facts */}

                    <div className="evidence-section">

                      <div className="evidence-section-title">

                        <span className="section-marker explicit-marker">
                          ✓
                        </span>

                        <span>
                          Explicit facts
                        </span>

                      </div>

                      <div className="evidence-list">

                        {result.evidence_analysis
                          ?.explicit_facts?.map(
                            (item, index) => (
                              <div
                                className="evidence-row"
                                key={`explicit-${index}`}
                              >

                                <span className="row-icon explicit-icon">
                                  ✓
                                </span>

                                <span>
                                  {item}
                                </span>

                              </div>
                            )
                          )}

                      </div>

                    </div>

                    {/* Derived facts */}

                    <div className="evidence-section">

                      <div className="evidence-section-title">

                        <span className="section-marker derived-marker">
                          ≈
                        </span>

                        <span>
                          Derived facts
                        </span>

                      </div>

                      <div className="evidence-list">

                        {result.evidence_analysis
                          ?.derived_facts?.map(
                            (item, index) => (
                              <div
                                className="evidence-row"
                                key={`derived-${index}`}
                              >

                                <span className="row-icon derived-icon">
                                  ≈
                                </span>

                                <span>
                                  {item}
                                </span>

                              </div>
                            )
                          )}

                      </div>

                    </div>

                    {/* Unsupported claims */}

                    <div className="evidence-section">

                      <div className="evidence-section-title">

                        <span className="section-marker unsupported-marker">
                          !
                        </span>

                        <span>
                          Unsupported claims
                        </span>

                      </div>

                      <div className="evidence-list">

                        {result.evidence_analysis
                          ?.unsupported_claims?.map(
                            (item, index) => (
                              <div
                                className="evidence-row unsupported-row"
                                key={`unsupported-${index}`}
                              >

                                <span className="row-icon unsupported-icon">
                                  !
                                </span>

                                <span>
                                  {item}
                                </span>

                              </div>
                            )
                          )}

                      </div>

                    </div>

                    {/* Causality */}

                    <div className="causal-check">

                      <div>

                        <span className="eyebrow">
                          CAUSALITY CHECK
                        </span>

                        <p>
                          Does the supplied evidence
                          establish cause and effect?
                        </p>

                      </div>

                      <strong
                        className={
                          result.evidence_analysis
                            ?.causal_claim_supported
                            ? "causal-yes"
                            : "causal-no"
                        }
                      >
                        {result.evidence_analysis
                          ?.causal_claim_supported
                          ? "Established"
                          : "Not established"}
                      </strong>

                    </div>

                  </div>

                </>

              ) : error ? (

                /* =================================
                    ERROR
                ================================== */

                <div className="analysis-state error-state">

                  <div className="result-icon">
                    !
                  </div>

                  <h3>
                    Connection error
                  </h3>

                  <p>
                    {error}
                  </p>

                </div>

              ) : (

                /* =================================
                    EMPTY STATE
                ================================== */

                <div className="analysis-state">

                  <div className="empty-icon">
                    ✦
                  </div>

                  <h3>
                    Ready to analyze
                  </h3>

                  <p>
                    Enter a claim and supporting
                    evidence to generate an
                    evidence report.
                  </p>

                </div>
              )}

            </div>
          </div>
        </section>

        {/* =====================================
            HOW IT WORKS
        ====================================== */}

        <section
          className="steps-section"
          id="how-it-works"
        >

          <div className="section-heading centered">

            <span className="eyebrow">
              HOW IT WORKS
            </span>

            <h2>
              AI reasoning with independent checks.
            </h2>

            <p>
              RealityCheck combines language
              understanding with deterministic
              validation instead of blindly trusting
              one model response.
            </p>

          </div>

          <div className="steps-grid">

            <div className="step-card">

              <span className="step-number">
                01
              </span>

              <h3>
                Extract
              </h3>

              <p>
                Identify the important facts and
                numerical values from the claim and
                evidence.
              </p>

            </div>

            <div className="step-card">

              <span className="step-number">
                02
              </span>

              <h3>
                Verify
              </h3>

              <p>
                Independently calculate and compare
                numerical claims using deterministic
                Python logic.
              </p>

            </div>

            <div className="step-card">

              <span className="step-number">
                03
              </span>

              <h3>
                Explain
              </h3>

              <p>
                Present the result with a clear
                explanation of what the evidence
                actually supports.
              </p>

            </div>

          </div>
        </section>

        {/* =====================================
            FOOTER
        ====================================== */}

        <footer id="about">

          <div className="brand">

            <div className="brand-mark">
              R
            </div>

            <span>
              RealityCheck
            </span>

            <span className="brand-ai">
              AI
            </span>

          </div>

          <p>
            Evidence first. Confidence second.
          </p>

        </footer>

      </main>
    </div>
  );
}

export default App;