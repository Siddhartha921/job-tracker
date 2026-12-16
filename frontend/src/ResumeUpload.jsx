// frontend/src/ResumeUpload.jsx

import { useEffect, useRef, useState } from "react";
import api, { getErrorMessage } from "./api";

export default function ResumeUpload() {
  const [current, setCurrent] = useState(null);
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [uploading, setUploading] = useState(false);
  const formRef = useRef(null);

  // Loads the current resume; a 404 just means none has been uploaded yet
  async function fetchCurrent() {
    try {
      const response = await api.get("/resume/");
      setCurrent(response.data);
    } catch (err) {
      setCurrent(null);
    }
  }

  useEffect(() => {
    fetchCurrent();
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    if (!file) return;

    setError("");
    setMessage("");
    setUploading(true);

    const formData = new FormData();
    formData.append("file", file);

    try {
      await api.post("/resume/", formData);
      setMessage("Resume uploaded.");
      setFile(null);
      formRef.current.reset();
      await fetchCurrent();
    } catch (err) {
      setError(getErrorMessage(err, "Could not upload the resume."));
    } finally {
      setUploading(false);
    }
  }

  return (
    <section className="resume-upload">
      <h2>Resume</h2>

      {current ? (
        <div className="current-resume">
          <p>Current file: {current.original_name}</p>
          <p>Uploaded: {new Date(current.uploaded_at).toLocaleString()}</p>
        </div>
      ) : (
        <p>No resume uploaded yet.</p>
      )}

      <form ref={formRef} onSubmit={handleSubmit}>
        <label>
          Choose a PDF (5 MB max)
          <input
            type="file"
            accept="application/pdf,.pdf"
            onChange={(e) => setFile(e.target.files[0] || null)}
          />
        </label>

        <button type="submit" disabled={!file || uploading}>
          {uploading ? "Uploading..." : "Upload resume"}
        </button>
      </form>

      {message && <p className="success">{message}</p>}
      {error && <p className="error">{error}</p>}
    </section>
  );
}