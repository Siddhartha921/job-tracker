// frontend/src/ApplicationDetail.jsx

import { useEffect, useState } from "react";
import api, { getErrorMessage } from "./api";

export default function ApplicationDetail({ applicationId, onEdit, onBack }) {
  const [app, setApp] = useState(null);
  const [error, setError] = useState("");
  const [match, setMatch] = useState(null);
  const [matchError, setMatchError] = useState("");
  const [checkingMatch, setCheckingMatch] = useState(false);

  useEffect(() => {
    let ignore = false;

    api
      .get(`/applications/${applicationId}/`)
      .then((response) => {
        if (!ignore) setApp(response.data);
      })
      .catch((err) => {
        if (!ignore) setError(getErrorMessage(err, "Could not load the application."));
      });

    return () => {
      ignore = true;
    };
  }, [applicationId]);

  async function handleDelete() {
    if (!window.confirm("Delete this application? This cannot be undone.")) return;

    try {
      await api.delete(`/applications/${applicationId}/`);
      onBack();
    } catch (err) {
      setError(getErrorMessage(err, "Could not delete the application."));
    }
  }

  async function handleMatch() {
    setMatch(null);
    setMatchError("");
    setCheckingMatch(true);

    try {
      const response = await api.get(`/applications/${applicationId}/match/`);
      setMatch(response.data);
    } catch (err) {
      setMatchError(getErrorMessage(err, "Could not check the match."));
    } finally {
      setCheckingMatch(false);
    }
  }

  if (error) {
    return (
      <div>
        <p className="error">{error}</p>
        <button onClick={onBack}>Back to list</button>
      </div>
    );
  }

  if (!app) return <p>Loading...</p>;

  return (
    <section className="application-detail">
      <button onClick={onBack}>Back to list</button>

      <h2>
        {app.role_title} at {app.company_name}
      </h2>
      <span className={`badge ${app.status}`}>{app.status}</span>

      <dl>
        <dt>Job URL</dt>
        <dd>
          {app.job_url ? (
            <a href={app.job_url} target="_blank" rel="noreferrer">
              {app.job_url}
            </a>
          ) : (
            "None"
          )}
        </dd>

        <dt>Applied on</dt>
        <dd>{app.applied_on || "Not applied yet"}</dd>

        <dt>Notes</dt>
        <dd>{app.notes || "None"}</dd>
      </dl>

      <h3>Job description</h3>
      <p className="job-description">{app.job_description || "None"}</p>

      <h3>Status history</h3>
      <ul>
        {app.status_changes.map((change, index) => (
          <li key={index}>
            {change.old_status ? `${change.old_status} to ${change.new_status}` : `Created as ${change.new_status}`}
            {" - "}
            {new Date(change.changed_at).toLocaleString()}
          </li>
        ))}
      </ul>

      <h3>Resume match</h3>
      <button onClick={handleMatch} disabled={checkingMatch}>
        {checkingMatch ? "Checking..." : "Check resume match"}
      </button>
      {matchError && <p className="error">{matchError}</p>}
      {match && (
        <div>
          <p>Match: {match.match_percent}%</p>
          <p>Matched: {match.matched.join(", ") || "None"}</p>
          <p>Missing: {match.missing.join(", ") || "None"}</p>
        </div>
      )}

      <div className="form-actions">
        <button onClick={() => onEdit(applicationId)}>Edit</button>
        <button className="danger" onClick={handleDelete}>
          Delete
        </button>
      </div>
    </section>
  );
}