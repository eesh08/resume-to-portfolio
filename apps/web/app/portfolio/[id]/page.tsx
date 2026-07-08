"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { useParams } from "next/navigation";

import { API_BASE, apiFetch } from "@/components/api";

type Section = {
  id: string;
  section_type: string;
  content_json: Record<string, unknown>;
};

type Portfolio = {
  id: string;
  title: string;
  slug: string;
  status: string;
  sections: Section[];
};

export default function PortfolioEditorPage() {
  const { id } = useParams<{ id: string }>();
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState<string>("");

  const load = useCallback(async () => {
    try {
      const data = await apiFetch(`/portfolios/${id}`);
      setPortfolio(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load portfolio");
    }
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  async function saveSection(sectionId: string, content: string) {
    setSaving(sectionId);
    setError("");
    try {
      const parsed = JSON.parse(content);
      await apiFetch(`/portfolios/${id}/sections/${sectionId}`, {
        method: "PATCH",
        body: JSON.stringify({ content_json: parsed })
      });
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save section");
    } finally {
      setSaving("");
    }
  }

  async function setPublish(publish: boolean) {
    try {
      await apiFetch(`/portfolios/${id}/${publish ? "publish" : "unpublish"}`, { method: "POST" });
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update publish state");
    }
  }

  if (!portfolio) {
    return (
      <main className="container">
        <div className="card">Loading...</div>
      </main>
    );
  }

  return (
    <main className="container">
      <div className="card">
        <h2>{portfolio.title}</h2>
        <p className="muted">Status: {portfolio.status}</p>
        <div className="row">
          <button className="button" onClick={() => setPublish(true)}>
            Publish
          </button>
          <button className="button secondary" onClick={() => setPublish(false)}>
            Unpublish
          </button>
          <Link className="button secondary" href={`${API_BASE}/p/${portfolio.slug}`} target="_blank">
            Open API JSON
          </Link>
          <Link className="button secondary" href={`/p/${portfolio.slug}`} target="_blank">
            Open Public Template
          </Link>
        </div>
      </div>

      {portfolio.sections.map((section) => (
        <EditableSection key={section.id} section={section} onSave={saveSection} saving={saving === section.id} />
      ))}

      {error ? <p style={{ color: "crimson" }}>{error}</p> : null}
    </main>
  );
}

function EditableSection({
  section,
  onSave,
  saving
}: {
  section: Section;
  onSave: (id: string, content: string) => Promise<void>;
  saving: boolean;
}) {
  const [content, setContent] = useState(JSON.stringify(section.content_json, null, 2));

  return (
    <div className="card">
      <h3>{section.section_type.toUpperCase()}</h3>
      <textarea className="textarea" value={content} onChange={(e) => setContent(e.target.value)} />
      <button className="button" onClick={() => onSave(section.id, content)} disabled={saving}>
        {saving ? "Saving..." : "Save section"}
      </button>
    </div>
  );
}
