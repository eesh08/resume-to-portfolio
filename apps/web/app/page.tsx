import Link from "next/link";

export default function HomePage() {
  return (
    <main className="container">
      <div className="card">
        <h1>AI Resume to Portfolio Builder</h1>
        <p className="muted">Sprint 1 MVP: auth, upload, generate, edit, publish.</p>
        <div className="row">
          <Link className="button" href="/login">
            Login
          </Link>
          <Link className="button secondary" href="/register">
            Register
          </Link>
        </div>
      </div>
    </main>
  );
}
