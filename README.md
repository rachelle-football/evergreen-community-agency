# Evergreen Community Agency · Our First AI Company

A whole company where every employee is an AI with a job and a contract, organised in five departments with heads.
The only human is the owner: he hires, approves the price list and every quotation, decides discounts, settles disagreements and confirms payment.
A science-competition project (Technology category) by Ali Hamadeh, Grade 7, Evergreen School.

**Live app:** https://rachelle-football.github.io/evergreen-community-agency/

## The company

| Department (head) | Employees |
|---|---|
| Management (Maya, CEO) | Maya CEO · Karim Project Manager |
| Creative (Nour, Art Director) | Nour · Dana Designer · Sami Copywriter |
| Technology (Omar, Lead Developer) | Omar |
| Business (Lara, Sales Manager) | Lara · Rami Finance · Lina Marketing · Jad Strategist |
| Operations (Hiba, Legal Advisor) | Hiba · Ziad Logistics · Yara Quality |

The owner can hire more employees at any time (name, role, contract).

## The life of a project

1. **New project** – client, project name, what the client wants, audience, language, deliverables (text, logo, poster, video script, website, business study, marketing plan, printing plan).
2. **Quotation** – Sales writes the proposal, Finance prices it from the company price list (which Finance proposed and the owner approved), Legal writes the terms. The owner edits prices, adds a discount, approves, prints the PDF.
3. **Client approved → work starts** – CEO kickoff; the Project Manager assigns each deliverable to an employee with days, words before designs, designs before the website.
4. **Design studio** (logos, posters) – every designer proposes a design, they discuss each other's proposals, Marketing gives its view, the head of Creative chooses (the owner can pick another one).
5. **Department meeting and review** – colleagues give opinions; the head of department (or the CEO for a head's own work) answers OK or CHANGE; the employee redoes or disagrees.
6. **Agreement → ships. Disagreement → owner** – two versions, A and B, side by side; the owner chooses with a reason, or sends the work back with a note.
7. **Delivery, invoice, payment** – deliverables sheet and invoice print as PDF; the owner marks the invoice paid. The Projects page shows every project: status, amount, paid or unpaid.

Every opinion, agreement, disagreement and decision is recorded under **Owner decisions**. The Company page shows a live activity feed.

## How to run it

1. Open the live app (link above) or `index.html`.
2. **Settings**: owner name. Outside claude.ai, paste a Claude API key (it is stored only in your browser). Inside claude.ai no key is needed.
3. **Price List**: ask Finance to propose, then approve.
4. **New Project** → approve the quotation → "Client approved" → watch the work → invoice.

Everything is saved in the browser (localStorage). Settings → Export / Import moves the data to another computer.

## Files

- `index.html` – the whole app (no build, no server).
- `test/e2e.py` – Playwright end-to-end test with a mocked AI.

## Honesty note

The idea of a company run by AI agents comes from open-source projects such as Paperclip (2026). This app uses none of their code.
What Ali designed and tested: the departments with heads, the quotation and invoice flow, the design studio, the decision rule with two versions for the owner, and the experiment.
The employees think with Claude (Anthropic); the app was built with help from Claude. MIT license.
