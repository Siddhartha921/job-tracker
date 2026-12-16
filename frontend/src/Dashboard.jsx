// frontend/src/Dashboard.jsx

import { useEffect, useState } from "react";
import api, { getErrorMessage } from "./api";

const STATUS_ORDER = ["saved", "applied", "interview", "offer", "rejected", "withdrawn"];

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let ignore = false;

    api
      .get("/applications/dashboard/")
      .then((response) => {
        if (!ignore) setData(response.data);
      })
      .catch((err) => {
        if (!ignore) setError(getErrorMessage(err, "Could not load the dashboard."));
      });

    return () => {
      ignore = true;
    };
  }, []);

  if (error) return <p className="error">{error}</p>;
  if (!data) return <p>Loading...</p>;

  return (
    <section>
      <h2>Dashboard</h2>

      <div className="stat-grid">
        {STATUS_ORDER.map((status) => (
          <div key={status} className={`stat-card ${status}`}>
            <span className="stat-number">{data.counts[status]}</span>
            <span className="stat-label">{status}</span>
          </div>
        ))}
      </div>

      <div className="summary">
        <p>Applied pool: {data.applied_pool}</p>
        <p>Responses (interview or offer): {data.responses}</p>
        <p>Response rate: {data.response_rate}%</p>
      </div>
    </section>
  );
}