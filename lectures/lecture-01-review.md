# Lecture 1 study page: audit report

Page: `lecture-01-what-is-an-agent.html` · Recording: https://www.youtube.com/watch?v=UwfjzyLnvMg · Slides: lecture-01-agents.pdf (39 pages)

## Sources
- I fetched the transcript again with youtube-transcript `get_timed_transcript` (1,648 snippets, about 67:50 long). Its text matches the saved `sources/lecture-01-transcript.txt`; only the timestamp format differs, so I kept the saved file.
- I extracted all 39 slides with pdf `get_page_text` (format "text"). They match the saved `sources/lecture-01-slides.txt` apart from whitespace, so I kept the saved file.
- I checked readings and grading against the course site bundle (`/assets/index-*.js`).

## Issues found and fixed

### Timestamps
Most ▶ buttons were 5–32 s off. All 38 timed buttons now start within a few seconds of the moment they name, using line-level transcript times. Each label matches its seconds value.

| Card | Old → new |
|---|---|
| 1 | 1:25 (C compiler) and 2:22 (inbox) re-timed; added 3:11 (what went wrong) |
| 2 | 200 → 229 (3:49, class poll) |
| 3 | 420 → 435 (7:15), 505 → 509 (8:29) |
| 4 | 925 → 933 |
| 5 | 1080 → 1094 |
| 6 | 1150 → 1163 |
| 7 | 1270 → 1290, 1318 → 1313 |
| 8 | 1380 → 1387 |
| 9 | 1455 → 1465 |
| 10 | 1590 → 1614, 1680 → 1694 |
| 11 | 1800 → 1832, 1860 → 1867 |
| 12 | 1980 → 1993, 2595 → 2610 |
| 13 | 2115 → 2135, 2250 → 2246, 2310 → 2315 |
| 14 | 2480 → 2490 |
| 15 | 2760 → 2775, 2995 → 3006 |
| 16 | 3090 → 3109 |
| 17 | 3245 → 3220 |
| 18 | 3510 → 3525, 3680 → 3699, 3860 → 3881 |

### Claims that went beyond or misstated the sources
- **Card 1:**
  - The inbox instruction now matches slide 3: trash everything not already on the keep list.
  - The compaction cause is now hedged as Daniel's explanation, not stated as fact. The recap line is hedged the same way.
  - The quiz explanation no longer blames the harness.
- **Card 2:** The poll analysis is now labelled *Beyond the lecture*. Daniel's actual takeaway comes first.
- **Card 3:** Added Graham's line that agents "can debug their own problems".
- **Card 4:** Reward from user feedback is now tied to Valerie Chen's guest lecture. I removed an unsupported sentence.
- **Card 6:**
  - Removed the claim that each model was trained on "its own template", so tools work badly across models. It was not in the lecture.
  - Replaced it with the lecture's point: the model must be trained on the format or shown a few examples. Tool formats are covered in the next lecture.
  - Added the weather.gov example.
- **Card 7:**
  - "Code is more effective than JSON" is now Daniel's hedged statement, with trade-offs covered "in a couple of lectures".
  - "Loops, pipes, composition" was not said in the lecture, so I removed it.
  - CodeAct is now described as a Lecture 2 reading.
- **Card 8:** "Engine" is now quoted as in the lecture. The "car" metaphor was the page's own addition and was dropped. Toolformer now has its venue and a ▶ 24:03 button.
- **Card 10:**
  - A code comment presented the trajectory's system prompt as mini-swe-agent's template. I made it neutral.
  - The code is now labelled "simplified from slide 15" and links to the exact source lines.
  - The Assignment 1 note now matches the transcript: a ReAct loop on a chess-engine repo, and your code will look different.
- **Card 11:** Graham said the students' frustrations "don't exactly align" with his slide. He linked only forgetting → long-context coherence (and memory) and "1,000 lines" → environment understanding ("a different variety of verbose"). The other 8 mappings are now tagged "our mapping". The 1,000-lines example was a student's, not "Graham's own example".
- **Card 12:** The safety capability now points to Lectures 13 & 16 (two safety lectures on the site), not only 13.
- **Card 13:** Added the class vote at 36:06: few students picked training, many picked harness engineering.
- **Card 14:**
  - "80% had never done RL with LMs at all" is now the transcript's rough count: about 10% had done RL for agents, about 80% had not.
  - The music example now uses Graham's "Claude 4.7 → 4.8" framing.
- **Card 15:** The Hugging Face story now says "the newest OpenAI model", lists insufficient guardrails as a failure, and says "not enough monitoring" instead of "no monitoring".
- **Card 16:** The KV-cache quiz explanation now keeps to what Graham said (256k vs 16–32k contexts, so caching is needed). The prefix-reuse reasoning is marked *Beyond the lecture*.
- **Card 17:**
  - The orchestrator examples now say the slide has LangChain, and Graham said it "should have been LangGraph".
  - The workflow row now matches the lecture: coding agents keep agent-to-agent interaction simpler, orchestrators use declarative workflows.
  - Added the quote "they both have their place".
- **Card 18:**
  - The AI-policy quiz-generation point is now "considering", as in the lecture.
  - The prerequisite note now follows slide 35. The previous "LTI LM/NLP courses / industry" wording was not in the sources.
- **Poll widget data:** Removed the page's own rationales ("read-only and reversible", "legal stakes", "low stakes, clear success criterion", "severe, personal…"). The class results and Daniel's remarks remain.

### Coverage gaps added
- Teaching team (slide 7, ▶ 12:03) and compute sponsors (slide 8, ▶ 14:52), on card 3.
- Toolformer moment (▶ 24:03) and the levers class vote (▶ 36:06).
- Card 18 additions:
  - tentative assignment dates and descriptions (slide 33, ▶ 59:45)
  - semester arc (slide 34, ▶ 60:34)
  - prerequisite form due Thu Aug 27 (slide 35)
  - highlights due within 24 h, starting Thursday, and "nothing was new" is also useful feedback (slide 36, ▶ 63:18)
  - slack rules, including project proposal and report vs presentation (slide 38, ▶ 66:46)
- Readings: added "References from the slides":
  - the Carlini/Anthropic C-compiler post and repo
  - Summer Yue's post
  - the OpenHands visual-debugging video
  - Russell & Norvig
  - the exact mini-swe-agent loop and template lines
  - SWE-bench

The Lecture 1 readings (Toolformer, ReAct, mini-swe-agent) match the course site.

### Quizzes
I checked all 11 quizzes; every answer is correct. Explanations were changed only where noted above (cards 1, 7 and 16).

## Browser verification (http://127.0.0.1:8769, browser canvas)
- **Navigation:** prev/next goes through all 20 cards, the progress bar fills to 100%, and the table of contents builds.
- **Quizzes and images:** all 11 quizzes show feedback, and all 3 base64 slide images load.
- **Widgets:** each of these works:
  - poll, with class comparison
  - both sorters
  - token stepper and reset
  - template toggle
  - ReAct loop simulator and reset
  - mini-swe hover notes
  - frustration chips, showing the new labels
  - capabilities grid
  - systems diagram
  - highlight box saving to localStorage
- **▶ dock:** opens the embed at the right `start=` (tested at 24:25).
- **Errors:** no JS errors were captured during the interactions. After a clean reload, every script-built widget rendered.
- I stopped the server afterwards.

## Remaining caveats
- **Course site differs from the lecture.** The site now lists different grading (A1 10 / A2 15 / A3 15 / highlights 10 / project hours 5 / poster 15 / report 30, teams of 2–4) and different due dates (A1 Sep 14, A2 Oct 1, A3 Oct 29, report Dec 4). The page shows the lecture's numbers plus a warning note pointing to the site and Canvas as authoritative.
- **RL show of hands is ambiguous.** The transcript's "80% have not done it" (card 14) is unclear; I read it as RL for agents.
- **Illustrative content.** The token-stepper text and chat-template rendering are illustrative, not from the slides.
- **Course facts shown as given.** The Lecture 2 / 13 / 16 cross-references follow the site's current schedule numbering, which may shift.
