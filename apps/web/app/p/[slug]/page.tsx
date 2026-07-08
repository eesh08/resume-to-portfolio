import { API_BASE } from "@/components/api";

type PublicPortfolio = {
  title: string;
  slug: string;
  sections: { id: string; section_type: string; content_json: Record<string, unknown> }[];
};

async function getPortfolio(slug: string): Promise<PublicPortfolio | null> {
  const response = await fetch(`${API_BASE}/p/${slug}`, { cache: "no-store" });
  if (!response.ok) {
    return null;
  }
  return response.json();
}

export default async function PublicPortfolioPage({ params }: { params: { slug: string } }) {
  const data = await getPortfolio(params.slug);
  if (!data) {
    return (
      <main className="container">
        <div className="card">Portfolio not found or not published.</div>
      </main>
    );
  }

  const hero = data.sections.find((section) => section.section_type === "hero")?.content_json ?? {};
  const about = data.sections.find((section) => section.section_type === "about")?.content_json ?? {};
  const skills = data.sections.find((section) => section.section_type === "skills")?.content_json ?? {};
  const projects = data.sections.find((section) => section.section_type === "projects")?.content_json ?? {};
  const contact = data.sections.find((section) => section.section_type === "contact")?.content_json ?? {};

  return (
    <main className="container">
      <section className="card">
        <h1>{String(hero.title || data.title)}</h1>
        <p className="muted">{String(hero.subtitle || "")}</p>
      </section>

      <section className="card">
        <h2>{String(about.title || "About")}</h2>
        <p>{String(about.body || "")}</p>
      </section>

      <section className="card">
        <h2>{String(skills.title || "Skills")}</h2>
        <ul>
          {Array.isArray(skills.items) ? skills.items.map((item) => <li key={String(item)}>{String(item)}</li>) : null}
        </ul>
      </section>

      <section className="card">
        <h2>{String(projects.title || "Projects")}</h2>
        {Array.isArray(projects.items)
          ? projects.items.map((project, index) => (
              <div key={index} className="card">
                <strong>{String((project as { name?: string }).name || "Project")}</strong>
                <p>{String((project as { description?: string }).description || "")}</p>
              </div>
            ))
          : null}
      </section>

      <section className="card">
        <h2>{String(contact.title || "Contact")}</h2>
        <p>Email: {String(contact.email || "N/A")}</p>
        <p>Phone: {String(contact.phone || "N/A")}</p>
      </section>
    </main>
  );
}
