# Judge Demonstration Script (2–3 Minutes)

## Core Pitch
> "AI coding and scoping tools love to guess missing details and present assumptions as facts. BriefReady never lets AI guess your project scope—every confirmed requirement must cite a verbatim substring from the client's original request, and everything missing is labeled `To be confirmed`."

## Step-by-Step Live Demo

### 1. Start on the Landing Workspace (`http://127.0.0.1:5173`)
- Point out the top-right **Sample Mode** (or **AI Ready**) indicator and **About & Privacy** button.
- Click **Analyse Request** with an empty box to show immediate client-side input validation (`"Please enter a project request."`).
- Open **About & Privacy** briefly to show zero default database storage, prompt-injection delimiters, and honest external API disclosure, then close it.

### 2. Run the Clothing E-Commerce Demo Scenario
- Click **Use example** under **Demo Scenario: Clothing E-Commerce**, loading:
  > `Build a modern e-commerce website for my clothing brand. It should be ready quickly. I will provide the product images.`
- Click **Analyse Request**.

### 3. Walk Through the Evidence-Backed Dashboard
- Point out the **Sample Mode** banner (honest disclosure when no provider key is configured) and the **Original Request** pinned on the left with a **Copy** button.
- **Confirmed (3):**
  - `E-commerce website` (cites `"e-commerce website"`)
  - `Client business domain: clothing brand` (cites `"clothing brand"`)
  - `I will provide the product images` (Responsibility, cites `"I will provide the product images."`)
- **Vague Language (2) & Unclear (2):**
  - Flags `"modern"` and `"quickly"` as vague, preventing them from being treated as confirmed scope.
- **Missing (7):**
  - Explicitly surfaces unstated blockers: **Page count**, **Required features**, **Payment methods**, **Shipping requirements**, **Exact deadline**, **Budget/platform constraints**, and **Acceptance criteria**—with empty `evidence` (never fabricated quotes).
- **Prioritized Client Questions & Editable Brief:**
  - Show the prioritized questions mapped to those exact gaps.
  - Click **Edit** on the **Editable Brief**, adjust a line, click **Save**, and click **Copy Brief** to demonstrate `"Copied"` feedback.
  - Toggle an item in **Deliverables Checklist** (which includes only confirmed deliverables: `E-commerce website`).
- Switch to mobile width or show the **All Sections / Confirmed / Unclear / Missing** filter tabs, then click **New Analysis** to reset cleanly.
