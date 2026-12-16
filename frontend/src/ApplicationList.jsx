// frontend/src/ApplicationList.jsx

import { useEffect, useState } from "react";
import api, { getErrorMessage } from "./api";

const PAGE_SIZE = 10;
const STATUSES = ["saved", "applied", "interview", "offer", "rejected", "withdrawn"];

export default function ApplicationList({ onOpen, onNew }) {
  const [items, setItems] = useState([]);
  const [count, setCount] = useState(0);
  const [page, setPage] = useState(1);
  const [status, setStatus] = useState("");
  const [search, setSearch] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let ignore = false;

    async function load() {
      setLoading(true);
      setError("");
      try {
        const response = await api.get("/applications/", {
          params: {
            page,
            status: status || undefined,
            search: search || undefined,
          },
        });
        if (!ignore) {
          setItems(response.data.results);
          setCount(response.data.count);
        }
      } catch (err) {
        if (!ignore) setError(getErrorMessage(err, "Could not load applications."));
      } finally {
        if (!ignore) setLoading(false);
      }
    }

    load();

    // Runs before the next effect, so old responses are ignored
    return () => {
      ignore = true;
    };
  }, [page, status, search]);

  const totalPages = Math.max(1, Math.ceil(count / PAGE_SIZE));

  return (
    <section>
      <div className="toolbar">
        <h2>Applications</h2>
        <button onClick={onNew}>New application</button>
      </div>

      <div className="filters">
        <input
          placeholder="Search company, role, or notes"
          value={search}
          onChange={(e) => {
            setSearch(e.target.value);
            setPage(1);
          }}
        />
        <select
          value={status}
          onChange={(e) => {
            setStatus(e.target.value);
            setPage(1);
          }}
        >
          <option value="">All statuses</option>
          {STATUSES.map((value) => (
            <option key={value} value={value}>
              {value}
            </option>
          ))}
        </select>
      </div>

      {error && <p className="error">{error}</p>}
      {loading && <p>Loading...</p>}

      {!loading && items.length === 0 && <p>No applications found.</p>}

      <ul className="application-list">
        {items.map((app) => (
          <li key={app.id}>
            <button className="link" onClick={() => onOpen(app.id)}>
              <strong>{app.role_title}</strong> at {app.company_name}
            </button>
            <span className={`badge ${app.status}`}>{app.status}</span>
          </li>
        ))}
      </ul>

      <div className="pagination">
        <button onClick={() => setPage((p) => p - 1)} disabled={page <= 1}>
          Previous
        </button>
        <span>
          Page {page} of {totalPages}
        </span>
        <button onClick={() => setPage((p) => p + 1)} disabled={page >= totalPages}>
          Next
        </button>
      </div>
    </section>
  );
}   