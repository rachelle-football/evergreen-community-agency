# Evergreen Community Agency · Our First AI Company

An agency where every employee is an AI agent. The human manager assigns a project; the team works, hands work to each other, argues, and comes to the manager only when it disagrees.
A science-competition project (Technology category) by Ali Hamadeh, Grade 7, Evergreen School.

**Live app:** https://rachelle-football.github.io/evergreen-community-agency/

## The idea

Most AI tools answer one person. This app runs a whole company of AI agents:

- **Creative Director** – turns the client brief into one task per agent, then reviews every result against the brief (dates, names, prices, audience, board priorities).
- **Art Director** – logo and visual identity (SVG).
- **Copywriter** – slogan and landing-page lines.
- **Video Writer** – a 20-second ad script, shot by shot.
- **Web Developer** – a one-page landing page (HTML).
- **Media Planner** – where and when the ad runs, and the ad budget.

The only human is the **board** (the student). The agents discuss each result between themselves.
When they agree, the work ships without the board. When they disagree, the agent prepares
**two versions** (A: the Director's way, B: its own way) and the board chooses, with a reason.

Every decision is written to the **board log**, and the **Campaign** sheet shows the finished
campaign together with its real cost: AI calls, minutes, agreements, disagreements, and a quote.

## How to run it

1. Open the live app (link above) or `index.html`.
2. **Agency** tab: write the client brief and the board priorities.
   Outside claude.ai, paste a Claude API key (it is stored only in your browser).
3. **Team** tab: *Hire the whole team*.
4. **Work** tab: *Run the campaign*, watch the agents work and argue, decide when asked.
5. **Campaign** tab: the finished campaign, cost and quote. *Print / save as PDF*.
6. **Experiment** tab: compare one agent alone, an agency with an AI board, and an agency with a human board.

## Files

- `index.html` – the whole app (no build step, no server).
- `test/e2e.py` – end-to-end test with a mocked Claude (Playwright).

Built with help from Claude.
