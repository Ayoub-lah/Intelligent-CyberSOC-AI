# Intelligent CyberSOC AI

## Project Overview

Intelligent CyberSOC AI is an AI-powered Security Operations
Center (SOC) assistant designed to support cybersecurity
analysts in alert analysis, incident investigation,
threat intelligence enrichment, and controlled response.

The project combines Small Language Models (SLMs),
Hybrid RAG, Knowledge Graphs, Agentic AI, LLM Security,
and LLMOps.

## Objectives

- Intelligent SOC alert analysis
- Automated alert triage
- Incident investigation and correlation
- Indicators of Compromise (IOC) extraction
- MITRE ATT&CK mapping
- Hybrid RAG for cybersecurity knowledge retrieval
- Knowledge Graph-based investigation
- Multi-agent SOC orchestration
- Human-approved incident response
- LLM security and monitoring
- SLM benchmarking and inference optimization

## Planned Architecture

```mermaid
flowchart TD
    A[SOC Alerts and Security Logs] --> B[FastAPI Backend]
    B --> C[LangGraph Multi-Agent System]
    C --> D[SLM Engine - Qwen and Phi]
    C --> E[Vector RAG]
    C --> F[Neo4j Knowledge Graph]
    D --> G[Security Validation]
    E --> G
    F --> G
    G --> H[Incident Analysis]
    H --> I[Human Approval]
    I --> J[Controlled Sandbox Response]
    K[LLMOps and Audit] -.-> C
    K -.-> D
    K -.-> J
    H --> L[React SOC Dashboard]
    L --> I
```

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, TypeScript, Tailwind CSS |
| Small Language Models | Qwen, Phi |
| Local Inference | Ollama |
| Optimized Inference | vLLM |
| Vector Database | ChromaDB |
| Knowledge Graph | Neo4j |
| Agent Orchestration | LangGraph |
| SIEM | Wazuh |
| IDS | Suricata |
| LLMOps | MLflow, Langfuse |
| Testing | Pytest |
| Deployment | Docker |

## Project Structure

```text
Intelligent-CyberSOC-AI/
├── backend/
├── frontend/
├── data/
├── experiments/
├── llmops/
├── sandbox/
├── tests/
├── notebooks/
├── docs/
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-lock.txt
└── README.md
```

## Installation

### Prerequisites

- Python 3.11
- Git

### Clone the repository

```bash
git clone https://github.com/Ayoub-lah/Intelligent-CyberSOC-AI.git
cd Intelligent-CyberSOC-AI
```

### Create a virtual environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements-lock.txt
```

### Configure environment variables

```bash
test -e .env || cp .env.example .env
```

### Start the backend

```bash
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 3000 --reload
```

### Start the dashboard

With the backend running on port 3000, open a second terminal. Use Node.js
20.19+ or 22.12+.

```bash
cd frontend
npm ci
npm run dev
```

Open the Vite URL printed in the terminal. Vite forwards API requests to the
backend. Run `npm run build` to type-check and compile the dashboard.

### Demonstration du prototype

Depuis le tableau de bord, créez deux alertes fictives sur `poste-demo-01`.
Ouvrez la seconde et retrouvez la première dans les incidents corrélés.
Consultez le niveau de risque, la justification et la référence du guide de
triage. Approuvez une simulation, refusez l’autre et consultez les journaux.
Rechargez la page pour vérifier la persistance des décisions dans SQLite.

Cette version utilise des règles locales et corrèle les alertes par nom de
poste. Une approbation ajoute une entrée de simulation à SQLite. Aucune
commande système ou action réseau n’est déclenchée. L’API de démonstration
est destinée à une utilisation locale et ne comporte pas encore
d’authentification ni d’attribution des décisions à un analyste.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application information |
| GET | /api/v1/health | Backend health check |
| GET | /docs | Swagger documentation |
| GET | /api/v1/incidents | List recent demo incidents |
| POST | /api/v1/incidents | Analyze a synthetic alert |
| GET | /api/v1/incidents/{id} | Read investigation and audit history |
| POST | /api/v1/incidents/{id}/decision | Approve a simulation or reject it |

## Testing

```bash
python -m pytest tests/ -v
```

The suite covers health, incident creation, host correlation, approval,
duplicate decisions, rejection and invalid inputs.

## Security Principles

The planned system follows these security principles:

- Least privilege
- Human-in-the-loop approval
- Controlled sandbox execution
- Prompt injection mitigation
- Structured output validation
- Sensitive data protection
- Auditability and traceability

## Project Roadmap

- [x] Project initialization
- [x] Backend architecture
- [x] Environment configuration
- [x] Initial automated tests
- [x] Local dashboard and auditable response simulation
- [ ] SOC dataset preparation
- [ ] SLM integration and benchmarking
- [ ] Vector RAG
- [ ] Knowledge Graph
- [ ] Hybrid RAG
- [ ] Multi-agent SOC workflow
- [ ] LLM Security
- [ ] Controlled response automation
- [ ] React SOC dashboard
- [ ] LLMOps and experimental evaluation
- [ ] Final documentation and demonstration

## Étude expérimentale

Le prototype à règles sert de référence mesurable. Les expériences restent à
réaliser. Utiliser un jeu d’alertes annotées, documenter sa provenance et
séparer les jeux de développement et de test par incident ou scénario.

| Comparaison | Protocole et métriques |
|---|---|
| Qwen / Phi, modèles de base / affinés | Même jeu de test, mêmes consignes. Mesurer précision, rappel, F1 macro et affirmations non étayées. |
| Sans RAG / vectoriel / graphe / hybride | Figement du corpus et du modèle. Mesurer rappel@k, fidélité des réponses et couverture des références. |
| FP16 / INT8 / INT4, cache et batching | Même matériel, mêmes requêtes et tailles d’entrée. Mesurer TTFT, débit et pic mémoire, en documentant les versions et réglages. |
| Agent unique / plusieurs agents | Mêmes alertes et mêmes permissions. Mesurer exactitude du triage, justesse des recommandations, échecs d’outils et latence. |
| Sécurité du LLM | Vérifier le traitement des entrées non fiables et la résistance aux demandes d’action non autorisées avec des données fictives. Mesurer les violations de politique et les faux positifs. |

Pour chaque exécution, conserver la version du modèle, du corpus et des
consignes, la configuration de recherche et les mesures brutes. Les résultats
comparatifs, leur analyse et la vidéo finale restent à produire.

### Trame de démonstration (4 min 30)

1. **0:00–0:40** — Présenter le problème, le périmètre et les composants.
2. **0:40–1:45** — Saisir deux alertes sur le même poste et montrer la corrélation.
3. **1:45–2:45** — Lire la justification, approuver une simulation et refuser l’autre.
4. **2:45–3:30** — Montrer le journal d’audit et la persistance après rechargement.
5. **3:30–4:30** — Présenter les mesures obtenues et les limites de la version démontrée.

## Academic Context

Master - IT Security and Big Data
Faculty of Sciences and Technologies of Tangier
Academic Year 2026-2027

## Project Status

Under active development.
## Avancement étape par étape

1. **Prototype défensif.** Le parcours local React → FastAPI → SQLite couvre
   l’alerte fictive, le triage, la corrélation par poste, la revue et l’audit.
2. **Données et recherche.** Le corpus contient six guides rédigés pour le
   projet et le jeu d’évaluation contient huit cas synthétiques annotés.
   Le classement vectoriel utilise TF-IDF et le graphe local relie une
   catégorie à ses guides. L’hybride combine les deux signaux.

   ```bash
   python -m experiments.rag_benchmark.run
   ```

   | Recherche | Rappel@2 | MRR@2 |
   |---|---:|---:|
   | Aucune | 0,00 | 0,00 |
   | TF-IDF | 0,75 | 0,75 |
   | Graphe local | 1,00 | 0,8125 |
   | Hybride | 1,00 | 1,00 |

   Le graphe reçoit la catégorie annotée et comporte deux guides par
   catégorie. Ces chiffres valident le fonctionnement du banc d’essai
   sur le corpus synthétique et ne mesurent pas la généralisation.
3. **LangGraph et Neo4j.** Le flux enchaîne le triage, la recherche de guides
   et la préparation de la revue humaine. L’API d’investigation utilise
   le graphe local pour rester disponible sans service externe.
   Une projection distincte importe les relations catégorie → guide dans
   Neo4j. Définir `NEO4J_PASSWORD` dans le shell avant de lancer ces commandes.

   ```bash
   docker compose up -d neo4j
   python -m backend.app.knowledge_graph.sync
   ```

4. **Modèles locaux.** Avec Ollama démarré et les modèles installés, comparer
   Qwen et Phi sur les mêmes cas. Les sorties sont validées par schéma et
   les références sont vérifiées contre les guides fournis. Les erreurs
   de validation comptent dans les résultats de classification.

   ```bash
   python -m experiments.slm_benchmark.run qwen2.5:1.5b phi3:mini
   python -m experiments.slm_benchmark.run qwen2.5:1.5b phi3:mini --mode vector
   ```

   Les modes `graph` et `hybrid` du banc d’essai reçoivent la catégorie
   annotée. Ils doivent être présentés comme des essais avec catégorie
   connue. Les mesures Qwen/Phi sont en attente d’un serveur Ollama et
   des modèles.
5. **Étapes restantes.** Étendre le graphe aux observables SOC et relier
   Neo4j à la recherche en ligne. Comparer les modèles de base et affinés,
   mesurer la quantification et le cache, comparer les agents, puis
   compléter le suivi LLMOps et les tests de sécurité. Reporter les
   résultats mesurés dans le rapport et enregistrer la démo finale.

Le banc d’inférence en flux mesure le délai jusqu’au premier token, le temps
total et le débit. Il conserve le digest et le niveau de quantification
annoncé par Ollama. Pour isoler l’effet de la quantification, fournir des
variantes du même modèle. Le réglage ci-dessous contrôle la rétention du
modèle en mémoire. Une expérience dédiée est nécessaire pour isoler le
cache KV.

```bash
python -m experiments.inference.run qwen2.5:1.5b phi3:mini
python -m experiments.inference.run qwen2.5:1.5b phi3:mini --unload-after-request
```

Les commandes d’évaluation produisent du JSON avec la date UTC, la plateforme
et les empreintes SHA-256 des données et du code d’évaluation. Conserver leurs
sorties pour comparer les exécutions. Cette traçabilité locale constitue la
première étape LLMOps du projet.

`python -m experiments.agent_benchmark.run` mesure le coût de l’orchestration
LangGraph par rapport à un appel direct à la même recherche. Les deux
parcours ont renvoyé les mêmes références pour les huit cas. Ce contrôle
ne remplace pas la comparaison entre agents utilisant des modèles.
