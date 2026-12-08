import { useEffect, useState, type FormEvent } from "react";
import { createRoot } from "react-dom/client";
import "./style.css";

const kinds = {
  failed_logins: "Échecs de connexion",
  endpoint_detection: "Détection sur un poste",
  policy_violation: "Écart de politique",
};

const statuses = { pending: "En attente", simulated: "Simulation consignée", rejected: "Refusé" };
const risks = { low: "Faible", medium: "Modéré", high: "Élevé" };
const events: Record<string, string> = {
  alert_received: "Alerte reçue",
  recommendation_created: "Recommandation générée",
  approved: "Simulation approuvée",
  rejected: "Recommandation refusée",
  simulation_recorded: "Simulation inscrite au journal",
};

type Incident = {
  id: string;
  host: string;
  kind: keyof typeof kinds;
  status: keyof typeof statuses;
  risk: keyof typeof risks;
  explanation: string;
  action: string;
  source: string;
};

type Detail = Incident & {
  related: Pick<Incident, "id" | "kind">[];
  evidence: { id: string; title: string; body: string }[];
  audit: { event: string; timestamp: string }[];
};

async function request<T>(path = "", body?: object): Promise<T> {
  const response = await fetch("/api/v1/incidents" + path, body && {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    throw new Error(typeof data.detail === "string" ? data.detail : `Requête échouée (HTTP ${response.status}).`);
  }
  return response.json();
}

function Dashboard() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [selected, setSelected] = useState<Detail>();
  const [kind, setKind] = useState<keyof typeof kinds>("failed_logins");
  const [host, setHost] = useState("poste-demo-01");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [loaded, setLoaded] = useState(false);

  async function run(operation: () => Promise<void>) {
    setError("");
    setBusy(true);
    try {
      await operation();
    } catch (problem) {
      setError(problem instanceof Error ? problem.message : "Erreur inattendue.");
    } finally {
      setBusy(false);
      setLoaded(true);
    }
  }

  useEffect(() => {
    void run(async () => setIncidents(await request()));
  }, []);

  const open = (id: string) => run(async () => setSelected(await request("/" + id)));

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void run(async () => {
      const incident = await request<Detail>("", { kind, host });
      setSelected(incident);
      setIncidents(previous => [incident, ...previous].slice(0, 100));
    });
  }

  function decide(id: string, decision: "approve" | "reject") {
    void run(async () => {
      const incident = await request<Detail>(`/${id}/decision`, { decision });
      setSelected(incident);
      setIncidents(previous => previous.map(item => item.id === id ? incident : item));
    });
  }

  return (
    <main>
      <header><h1>CyberSOC AI</h1><span>Laboratoire SOC</span></header>
      {error && <p role="alert" className="error">{error}</p>}
      <div className="workspace">
        <aside>
          <section>
            <h2>Alerte fictive</h2>
            <form onSubmit={submit}>
              <label>Type d’alerte<select value={kind} onChange={e => setKind(e.target.value as keyof typeof kinds)}>
                {Object.entries(kinds).map(([key, title]) => <option key={key} value={key}>{title}</option>)}
              </select></label>
              <label>Nom du poste<input value={host} onChange={e => setHost(e.target.value)} required maxLength={63} pattern="[a-zA-Z0-9][a-zA-Z0-9.\\-]*" /></label>
              <button disabled={busy}>Analyser l’alerte</button>
            </form>
          </section>
          <section>
            <h2>Incidents récents</h2>
            {!loaded && <p>Chargement…</p>}
            {loaded && !incidents.length && !error && <p>Aucun incident enregistré.</p>}
            <ul className="queue">{incidents.map(item => <li key={item.id}>
              <button className="row" disabled={busy} aria-pressed={selected?.id === item.id} onClick={() => void open(item.id)}>
                <strong>{kinds[item.kind]}</strong><span>{item.host} · {statuses[item.status]}</span>
              </button>
            </li>)}</ul>
          </section>
        </aside>
        <section className="investigation" aria-label="Détail de l’incident">
          {!selected ? <><h2>Investigation</h2><p>Analysez une alerte ou sélectionnez un incident dans la liste.</p></> : <>
            <p className="meta">{selected.host} · {statuses[selected.status]}</p>
            <h2>{kinds[selected.kind]}</h2>
            <p className={`risk ${selected.risk}`}>Risque {risks[selected.risk].toLowerCase()}</p>
            <p>{selected.explanation}</p>
            <p className="meta">Guide de triage {selected.source}</p>
            <h3>Guides de triage associés</h3>
            <ul>{selected.evidence.map(item => <li key={item.id}>
              <strong>{item.title}</strong> <span className="meta">({item.id})</span>
              <p>{item.body}</p>
            </li>)}</ul>
            <h3>Incidents sur le même poste</h3>
            {selected.related.length ? <ul>{selected.related.map(item => <li key={item.id}>
              <button className="link" disabled={busy} onClick={() => void open(item.id)}>{kinds[item.kind]}</button>
            </li>)}</ul> : <p>Aucune corrélation trouvée.</p>}
            <h3>Action proposée</h3>
            <p>{selected.action}</p>
            {selected.status === "pending" && <div className="actions">
              <button disabled={busy} onClick={() => decide(selected.id, "approve")}>Approuver la simulation</button>
              <button className="secondary" disabled={busy} onClick={() => decide(selected.id, "reject")}>Refuser</button>
            </div>}
            <h3>Journal d’audit</h3>
            <ol className="audit">{selected.audit.map((item, index) => <li key={index}>
              <span>{events[item.event] ?? item.event}</span>
              <time dateTime={item.timestamp}>{new Date(item.timestamp).toLocaleString("fr-FR")}</time>
            </li>)}</ol>
          </>}
        </section>
      </div>
    </main>
  );
}

createRoot(document.getElementById("root")!).render(<Dashboard />);
