# 11 — Complete 20-Minute Customer Discovery Call Script

## Golden Rule (The Mom Test)
Ask about **past actual behavior**, NEVER *"Would you use a tool that...?"* Avoid leading questions, avoid pitching during Minutes 0–12, and welcome *"no, this isn't painful"* as valuable data!

---

## Script (Exact Words to Say)

### Minutes 0–2: Introduction & Set Tone
> *"Thanks for making time, {Name}. I'm building an early open-source quality-control tool for technical docs and changelogs — I'm definitely not here to pitch you hard. For the first 10 minutes I just want to understand how your team actually reviews content today, and only if it seems relevant I'll show a quick 5-minute demo. Sound fair?"*

### Minutes 2–8: Problem Discovery (Past Behavior Only)
1. *"Walk me through the last changelog, doc update, or launch post you shipped — from engineering ticket/PR to live page. Who touched it?"*
2. *"Where are writers or engineers using Claude, Cursor, ChatGPT, or doc agents right now to draft? What actually broke the last time you relied on an AI draft?"*
3. *"What was the last draft that slipped an off-voice phrase, stale CLI flag, wrong number, or risky compliance claim? How did you catch it?"*
4. *"When someone edits a draft — say deletes hype or fixes a wrong timeout — where does that feedback go? Does it prevent the same mistake next week?"*
5. *"What tools do you already pay for or run (Vale, Grammarly, Writer, custom prompts, eval tools)? What do they miss?"*
6. *"If your AI provider updated its model tomorrow and tone drifted silently, how would you notice?"*

### Minutes 8–12: Quantify the Problem (Inputs for ROI Calculator)
> *"Just so I understand the real scale — rough estimates are totally fine:"*
- *"Roughly how many docs, changelogs, release notes, or blog drafts ship per month?"* (`outputs/mo`)
- *"On average, how many minutes does a senior writer or engineer spend fixing tone and fact-checking each one?"* (`min/doc`)
- *"Roughly who does that review — content lead, tech writer, or staff engineer?"* (maps to hourly cost)
- *"How often does an inaccurate number or risky claim slip past review per year — and what happens when it does?"*
- *"Are you tracking AI/LLM spend or prompt-maintenance hours separately?"*

### Minutes 12–17: Conditional Transition & Targeted Demo
> **If pain IS real:** *"That's super helpful — what you described about `{specific_pain}` is almost exactly what I built a prototype for. Want to see a 5-minute live check on a realistic changelog draft?"* *(Run `12_DEMO_PLAYBOOK.md` — show ONLY the workflow matching their pain!)*
>
> **If pain is NOT real:** *"Honestly, it sounds like your current workflow handles this well. I won't force a demo — can I ask who *does* struggle with this kind of AI-draft QA in your network?"*

### Minutes 17–20: Next Steps (Test Real Commitment!)
> *"If we tested this on 15–25 of your real, approved docs (running locally or inside your own GitHub Action — nothing public, zero confidential data needed), our founding rate for the first 5 teams is `$249` for 2 weeks, no auto-renewal, with a Day-10 before/after report. Would that be worth testing next week — or what would need to be true first?"*

---

## Polite Encouragement vs. Real Buying Intent

| Polite Encouragement (False Positive!) | Real Buying Intent (Green Light!) |
|---|---|
| *"This looks super cool! Keep me posted."* | *"Can we run this on last week's changelog PR tomorrow?"* |
| *"Yeah, AI slop is annoying in general."* | *"Our engineer spent 4 hours fixing hallucinated flags last Tuesday."* |
| *"Maybe next quarter once things calm down."* | *"Who needs to sign off on a `$249` card charge? Let's loop in {Owner}."* |
| *"Send me a deck and I'll share it around."* | *"Here are 3 public docs right now — show me what it flags."* |

---

## Customer Interview Notes Template
```markdown
- Date / Company / Contact / Role:
- Publishing volume (docs/mo):
- AI tools currently used:
- Current QA tools (Vale / Grammarly / manual / other):
- Last specific failure (verbatim story):
- Avg review minutes/doc + reviewer role:
- Annual factual/compliance incidents:
- Where feedback currently dies (PR comments / Slack / Notion):
- Reaction to `$249` 2-week pilot (exact quote!):
- Objections raised:
- Buying intent tier (1=Polite / 2=Curious / 3=Pilot Ready):
- Next action + date:
```
