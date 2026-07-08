"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { apiFetch, clearToken, getToken } from "@/components/api";

type PortfolioItem = {
  id: string;
  title: string;
  slug: string;
  status: string;
  theme: string;
};

export default function DashboardPage() {
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [resumeId, setResumeId] = useState("");
  const [jobMessage, setJobMessage] = useState("");
  const [error, setError] = useState("");
  const [items, setItems] = useState<PortfolioItem[]>([]);

  useEffect(() => {
    if (!getToken()) {
      router.push("/login");
      return;
    }
    loadPortfolios();
  }, [router]);

  async function loadPortfolios() {
    try {
      const response = await apiFetch("/portfolios/me");
      setItems(response.items ?? []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load portfolios");
    }
  }

  async function onUpload(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file) {
      setError("Choose a resume file first.");
      return;
    }
    try {
      setError("");
      const formData = new FormData();
      formData.append("file", file);
      const response = await apiFetch("/resumes/upload", { method: "POST", body: formData });
      setResumeId(response.resume_id);
      setJobMessage(`Uploaded resume: ${response.resume_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    }
  }

  async function generatePortfolio() {
    if (!resumeId) {
      setError("Upload a resume before generating.");
      return;
    }
    setError("");
    const response = await apiFetch("/portfolios/generate", {
      method: "POST",
      body: JSON.stringify({ resume_id: resumeId, theme: "default" })
    });
    setJobMessage(`Generation started. Job: ${response.job_id}`);
    pollJob(response.job_id);
  }

  async function pollJob(jobId: string) {
    const interval = setInterval(async () => {
      try {
        const status = await apiFetch(`/jobs/${jobId}`);
        setJobMessage(`Job status: ${status.status}`);
        if (status.status === "completed") {
          clearInterval(interval);
          setJobMessage("Portfolio created successfully.");
          loadPortfolios();
        }
        if (status.status === "failed") {
          clearInterval(interval);
          setError(status.error_message || "Generation failed");
        }
      } catch (err) {
        clearInterval(interval);
        setError(err instanceof Error ? err.message : "Failed to check job");
      }
    }, 2000);
  }

  function logout() {
    clearToken();
    router.push("/login");
  }

  return (
    <main className="container">
      <div className="card">
        <div className="row">
          <h2 style={{ flex: 1, margin: 0 }}>Dashboard</h2>
          <button className="button secondary" style={{ width: 120 }} onClick={logout}>
            Logout
          </button>
        </div>
      </div>

      <form className="card" onSubmit={onUpload}>
        <h3>1) Upload Resume</h3>
        <input
          className="input"
          type="file"
          accept=".pdf,.doc,.docx"
          onChange={(e) => setFile(e.target.files?.[0] ?? null)}
          required
        />
        <button className="button" type="submit">
          Upload
        </button>
      </form>

      <div className="card">
        <h3>2) Generate Portfolio</h3>
        <button className="button" onClick={generatePortfolio}>
          Generate
        </button>
        {jobMessage ? <p className="muted">{jobMessage}</p> : null}
      </div>

      <div className="card">
        <h3>My Portfolios</h3>
        {items.length === 0 ? <p className="muted">No portfolios yet.</p> : null}
        {items.map((item) => (
          <div key={item.id} className="card" style={{ marginBottom: 10 }}>
            <strong>{item.title}</strong>
            <p className="muted">
              Status: {item.status} | Theme: {item.theme}
            </p>
            <div className="row">
              <Link className="button" href={`/portfolio/${item.id}`}>
                Edit
              </Link>
              <Link className="button secondary" href={`/p/${item.slug}`} target="_blank">
                View Public
              </Link>
            </div>
          </div>
        ))}
      </div>

      {error ? <p style={{ color: "crimson" }}>{error}</p> : null}
    </main>
  );
}
