// frontend/src/ApplicationForm.jsx

import { useEffect, useState } from "react";
import api, { getErrorMessage } from "./api";

const STATUSES = ["saved", "applied", "interview", "offer", "rejected", "withdrawn"];

const EMPTY_FORM = {
  company_name: "",
  role_title: "",
  job_url: "",
  job_description: "",
  status: "saved",
  applied_on: "",
  notes: "",
};

export default function ApplicationForm({ applicationId, onSaved, onCancel }) {
  const [form, setForm] = useState(EMPTY_FORM);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  const isEdit = applicationId !== null && applicationId !== undefined;

  // In edit mode, load the existing application once
  useEffect(() => {
    if (!isEdit) return;

    let ignore = false;
    api
      .get(`/applications/${applicationId}/`)
      .then((response) => {
        if (!ignore) {
          setForm({
            ...EMPTY_FORM,
            ...response.data,
            applied_on: response.data.applied_on || "",
          });
        }
      })
      .catch((err) => {
        if (!ignore) setError(getErrorMessage(err, "Could not load application."));
      });

    return () => {
      ignore = true;
    };
  }, [applicationId, isEdit]);

  function handleChange(event) {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setSaving(true);

    // Send only the fields the user can edit
    const payload = {
      company_name: form.company_name,
      role_title: form.role_title,
      job_url: form.job_url,
      job_description: form.job_description,
      status: form.status,
      applied_on: form.applied_on || null,
      notes: form.notes,
    };

    try {
      if (isEdit) {
        await api.patch(`/applications/${applicationId}/`, payload);
      } else {
        await api.post("/applications/", payload);
      }
      onSaved();
    } catch (err) {
      setError(getErrorMessage(err, "Could not save the application."));
    } finally {
      setSaving(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="application-form">
      <h2>{isEdit ? "Edit application" : "New application"}</h2>

      <label>
        Company
        <input name="company_name" value={form.company_name} onChange={handleChange} required />
      </label>

      <label>
        Role title
        <input name="role_title" value={form.role_title} onChange={handleChange} required />
      </label>

      <label>
        Job URL
        <input name="job_url" type="url" value={form.job_url} onChange={handleChange} />
      </label>

      <label>
        Status
        <select name="status" value={form.status} onChange={handleChange}>
          {STATUSES.map((value) => (
            <option key={value} value={value}>
              {value}
            </option>
          ))}
        </select>
      </label>

      <label>
        Applied on
        <input name="applied_on" type="date" value={form.applied_on} onChange={handleChange} />
      </label>

      <label>
        Job description
        <textarea name="job_description" rows={6} value={form.job_description} onChange={handleChange} />
      </label>

      <label>
        Notes
        <textarea name="notes" rows={3} value={form.notes} onChange={handleChange} />
      </label>

      {error && <p className="error">{error}</p>}

      <div className="form-actions">
        <button type="submit" disabled={saving}>
          {saving ? "Saving..." : "Save"}
        </button>
        <button type="button" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </form>
  );
}