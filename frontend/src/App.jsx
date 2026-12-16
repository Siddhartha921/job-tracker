// frontend/src/App.jsx

import { useState } from "react";
import ApplicationDetail from "./ApplicationDetail";
import ApplicationForm from "./ApplicationForm";
import ApplicationList from "./ApplicationList";
import Dashboard from "./Dashboard";
import Login from "./login";
import ResumeUpload from "./ResumeUpload";

export default function App() {
  const [loggedIn, setLoggedIn] = useState(
    () => Boolean(localStorage.getItem("access_token"))
  );
  const [view, setView] = useState({ name: "list" });

  function goToList() {
    setView({ name: "list" });
  }

  function handleLogout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    setLoggedIn(false);
    setView({ name: "list" });
  }

  if (!loggedIn) {
    return <Login onLogin={() => setLoggedIn(true)} />;
  }

  let content;

  if (view.name === "list") {
    content = (
      <ApplicationList
        onNew={() => setView({ name: "new" })}
        onOpen={(id) => setView({ name: "detail", id })}
      />
    );
  } else if (view.name === "new") {
    content = (
      <ApplicationForm applicationId={null} onSaved={goToList} onCancel={goToList} />
    );
  } else if (view.name === "edit") {
    content = (
      <ApplicationForm
        applicationId={view.id}
        onSaved={() => setView({ name: "detail", id: view.id })}
        onCancel={() => setView({ name: "detail", id: view.id })}
      />
    );
  } else if (view.name === "detail") {
    content = (
      <ApplicationDetail
        applicationId={view.id}
        onEdit={(id) => setView({ name: "edit", id })}
        onBack={goToList}
      />
    );
  } else if (view.name === "dashboard") {
    content = <Dashboard />;
  } else if (view.name === "resume") {
    content = <ResumeUpload />;
  }

  return (
    <main>
      <header>
        <h1>Job Application Tracker</h1>
        <nav>
          <button onClick={goToList}>Applications</button>
          <button onClick={() => setView({ name: "dashboard" })}>Dashboard</button>
          <button onClick={() => setView({ name: "resume" })}>Resume</button>
          <button onClick={handleLogout}>Log out</button>
        </nav>
      </header>
      {content}
    </main>
  );
}