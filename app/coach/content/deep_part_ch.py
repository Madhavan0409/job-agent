"""Deep-topic blueprints, batch CH: HR strengths and salary, game input, and embedded fundamentals.

Five full-depth entries for topics that had none: two projects-track HR
topics, one game-development topic and two embedded topics. Each follows the
hand-written format - the mechanism, real trade-offs, a runnable example with
its exact output, a debugging case, five answered follow-ups, a spoken answer
and a project drill grounded in this repository.

Nothing here imports the application at import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "hr-strengths-weaknesses": {
        "depth": "full",
        "intro": (
            "In one sentence: a strength is a claim with evidence, a weakness is a real gap with a plan, "
            "and 'why hire you' is both of those aimed at the role. This lesson covers what makes each "
            "answer credible, a small checker you can run, and the follow-ups that separate a rehearsed "
            "script from self-awareness."
        ),
        "what": (
            "Three related HR questions. A strength answer needs one concrete example with a decision and "
            "an outcome, not an adjective. A weakness answer needs a real, non-disqualifying gap, what it "
            "cost, and what you changed. 'Why should we hire you' connects your training, projects and "
            "learning speed to the role's actual needs. All three are evidence problems: the interviewer "
            "is checking whether your claims survive one follow-up."
        ),
        "why": (
            "Because these questions are where a fresher's honesty and self-awareness are tested, and they "
            "are easy to fake badly. A strength with no example is forgettable; a fake weakness such as 'I "
            "work too hard' costs trust; claiming to be perfect under pressure invites a counterexample. A "
            "specific story gives the interviewer something to probe, and probing is what you want - you "
            "can only be hired on things you can explain."
        ),
        "where": [
            "The HR round of campus and fresher hiring",
            "The final manager round",
            "Answering 'why should we hire a fresher?'",
            "Internship-to-full-time conversion conversations",
            "Performance reviews, where the same evidence habit applies",
        ],
        "how": [
            "Pick a strength the role actually needs, not a random one.",
            "Attach one example: the situation, the decision you made, the outcome.",
            "Pick a real weakness that is not the core requirement of the job.",
            "State its cost honestly, then the specific action you took and what improved.",
            "For 'why hire you', map three specifics to the job description.",
            "Close with direction: what you want to learn next and why this role fits.",
            "Cut fillers and absolutes, and keep it under about ninety seconds.",
        ],
        "tradeoffs": [
            "Honesty vs impression: hiding the gap may win the round but costs trust on the job; naming it with a plan is stronger.",
            "Depth vs breadth: five shallow strengths are forgettable; one example you can defend is memorable.",
            "Real vs disqualifying weakness: choose something off the critical path, not the skill the role depends on.",
            "Polish vs authenticity: a rehearsed answer can sound fake; markers are prompts, not a script.",
            "Fresher status: you cannot win on years, so you compete on artefacts, pace and coachability - and must say so plainly.",
        ],
        "architecture": [
            "question type -> what counts as evidence -> one story -> one-line takeaway",
            "strength: claim -> example -> decision -> outcome",
            "weakness: real gap -> cost -> action -> result",
            "why hire: role need -> proof -> honest gap -> plan",
            "style layer: clarity and structure; correctness layer: is the evidence real",
        ],
        "worked_example": (
            "Run the lesson and read it as a checklist. 'I am a fast learner' gets 'add one concrete "
            "example' while the debugging answer passes on 'because'. The perfectionist line is rejected as "
            "a humble-brag before the plan is even considered - order matters, because 'so I now delegate' "
            "would otherwise pass the plan check. 'I sometimes over-engineer' fails only the plan check. "
            "The two why-hire answers separate 'I am the best candidate' from a role-fit claim. Every "
            "verdict is a prompt for a rewrite, not a score of the person."
        ),
        "skeleton": """EVIDENCE = ("because", "when ", "for example", "i built", "i debugged", "i measured")
PLAN = ("so i now", "now i ", "next i", "i practice", "i am learning")
HUMBLE_BRAG = ("work too hard", "perfectionist", "no weaknesses", "too dedicated")
ROLE_FIT = ("this role", "your team", "the job", "the position")

CASES = [
    ("strength", "I am a fast learner."),
]
# TODO: add one strength with evidence, two weaknesses and two why-hire answers

def review(kind, answer):
    # TODO: strength -> check EVIDENCE
    # TODO: weakness -> reject HUMBLE_BRAG first, then check PLAN
    # TODO: why hire -> check ROLE_FIT
    ...

# TODO: collect verdicts, align them and print
""",
        "implementation": """EVIDENCE = ("because", "when ", "for example", "i built", "i debugged", "i measured")
PLAN = ("so i now", "now i ", "next i", "i practice", "i am learning")
HUMBLE_BRAG = ("work too hard", "perfectionist", "no weaknesses", "too dedicated")
ROLE_FIT = ("this role", "your team", "the job", "the position")

CASES = [
    ("strength", "I am a fast learner."),
    ("strength", "I debug systematically because I log the retrieved chunk ids before changing code."),
    ("weakness", "I am a perfectionist and I work too hard."),
    ("weakness", "I used to rush estimates, so I now break work into small steps and check each one."),
    ("weakness", "I sometimes over-engineer solutions."),
    ("why hire", "I am the best candidate."),
    ("why hire", "I built two RAG projects, and this role needs someone who can ship end to end."),
]


def review(kind, answer):
    text = answer.lower()
    if kind == "strength":
        return "evidence found" if any(m in text for m in EVIDENCE) else "add one concrete example"
    if kind == "weakness":
        if any(brag in text for brag in HUMBLE_BRAG):
            return "humble-brag: pick a real weakness"
        return "plan found" if any(m in text for m in PLAN) else "add a specific plan"
    if kind == "why hire":
        return "role fit found" if any(m in text for m in ROLE_FIT) else "connect to the role"
    return "unknown kind"


verdicts = [(kind, answer, review(kind, answer)) for kind, answer in CASES]
width = max(len(verdict) for _, _, verdict in verdicts)
for kind, answer, verdict in verdicts:
    print(f"{kind:9s} {verdict:{width}s} <- {answer}")""",
        "line_notes": [
            "The marker tuples are heuristics, not judgement: a marker can appear in a bad answer and be missing from a good one.",
            "Lowercasing once at the top keeps every check case-insensitive without repeating .lower().",
            "The weakness branch rejects a humble-brag before it looks for a plan, because cliches often come with a plan attached.",
            "The why-hire branch only checks role vocabulary - it cannot tell whether the role claim is true.",
            "The alignment width is computed from the data, so adding a longer verdict does not break the table.",
            "Each printed line keeps the original answer next to the verdict so a human can disagree with the checker.",
        ],
        "expected_output": """strength  add one concrete example          <- I am a fast learner.
strength  evidence found                    <- I debug systematically because I log the retrieved chunk ids before changing code.
weakness  humble-brag: pick a real weakness <- I am a perfectionist and I work too hard.
weakness  plan found                        <- I used to rush estimates, so I now break work into small steps and check each one.
weakness  add a specific plan               <- I sometimes over-engineer solutions.
why hire  connect to the role               <- I am the best candidate.
why hire  role fit found                    <- I built two RAG projects, and this role needs someone who can ship end to end.""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Suppose the perfectionist answer is reported as 'plan found'. Print the branch order: the "
            "humble-brag check must run before the plan check, because a cliche often carries a plan ('...so "
            "I now delegate more'). Reorder the checks, then re-run all seven cases - not just the failing "
            "one - and confirm the other verdicts did not move. A second failure mode is the opposite: a "
            "genuine weakness phrased with a brag word ('I am too dedicated to code quality') is rejected "
            "even though it may be honest. That is the cost of keyword matching; the fix is a human review, "
            "not a longer list."
        ),
        "followups": [
            {
                "q": "Why is 'I work too hard' a bad weakness answer?",
                "a": "It is a humble-brag: it names no real cost and quietly asks for praise. The interviewer hears that you either lack self-awareness or are avoiding the question. Pick a real gap that is not the core requirement, say what it cost, and describe the specific change you made and what improved.",
            },
            {
                "q": "How do you choose which strength to present?",
                "a": "Start from the role's requirements, then pick the strength you can prove with a concrete story. Keep two or three prepared with different evidence - one technical, one about working with people - and choose in the room based on what the interviewer seems to care about. A fixed script ignores the role you are actually interviewing for.",
            },
            {
                "q": "What if you have no professional experience?",
                "a": "Use projects, training and coursework, and say 'fresher' plainly rather than implying otherwise. The evidence standard is the same: one example, one decision, one outcome. A debugging story from your own project is stronger than an adjective, and honesty about the gap plus a plan is exactly what the fresher question is testing.",
            },
            {
                "q": "How do you answer 'why should we hire you' without sounding arrogant?",
                "a": "Replace 'I am the best' with role-specific proof, one honest gap and a plan. The structure is: what the role needs, what you have already done that matches, what you would need to learn, and how you learn it. That reads as calibrated confidence rather than a claim the interviewer can knock down with one question.",
            },
            {
                "q": "How do you know an answer is good before the interview?",
                "a": "Record it, then check for one example, one decision and one outcome, with no filler or absolute claims. Ask a peer to interrupt with a follow-up - if the story survives, it is specific enough. The checker in this lesson only verifies that the markers are present; it cannot verify that the evidence is any good.",
            },
        ],
        "spoken_answer": (
            "For strengths I pick something the role needs and prove it with one story - I debug "
            "systematically, and when retrieval returned irrelevant chunks I compared chunk sizes and added "
            "metadata filtering instead of guessing at the model. For weaknesses I choose something real "
            "that is not the core requirement: I used to rush estimates, which caused rework, so I now break "
            "work into small steps and check each one, and my last project shipped on time. 'Why hire me' "
            "is the two together aimed at the job: I have built end-to-end RAG and dashboard projects, I am "
            "a fresher and say so, and I ramp up fast because I already learn stacks independently. I keep "
            "the evidence specific, cut absolutes, and keep it under ninety seconds."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/projects.py, hr-strengths-weaknesses, says 'Strength + evidence.' What counts as evidence in an interview answer?",
                "a": "One specific example with a decision and an outcome - 'when retrieval returned irrelevant chunks, I compared chunk sizes and added metadata filtering' - not an adjective. The topic's explanation makes exactly this point: a strength is credible only with an example. The checker in this lesson looks for evidence markers, but a marker is not proof; the listener still judges whether the example is real.",
            },
            {
                "q": "The proj-why-hire-you question in projects.py lists must_mention ['relevant projects', 'end-to-end', 'debugging', 'learning', 'honest', 'role fit']. Why 'honest' next to 'role fit'?",
                "a": "Because a fresher cannot win on experience, so the answer must sell capability without pretending to years. The question's advanced answer says to address the risk directly - what you lack in production experience you compensate with fundamentals and a short ramp-up - and to connect to the job description rather than claim to be the best. Honesty and role fit are the two halves of that.",
            },
            {
                "q": "app/coach/evaluation.py's _style_dimensions subtracts up to 15 points for FILLERS and counts STAR_MARKERS. How does that apply to a weakness answer?",
                "a": "The weakness answer is still a STAR story: the situation is the weakness, the action is the plan, the result is what improved. Fillers like 'basically' cost clarity; a STAR-shaped answer with a concrete action scores structure. The function is style only - it never decides whether the weakness is real, which is why the humble-brag list in this lesson exists.",
            },
            {
                "q": "evaluation.py's ABSOLUTES list includes 'always', 'never' and '100%'. Why is that list relevant to 'why should we hire you'?",
                "a": "Overclaims like 'I always deliver' or 'I never miss a deadline' invite a counterexample and read as sales rather than evidence. The rubric flags them because they are cheap signals of overclaim - the same issue the topic warns about when candidates list adjectives with no proof.",
            },
            {
                "q": "The topic says 'Show learning velocity as a fresher.' Where does the repo encode that, and what does it miss?",
                "a": "proj-why-hire-you's must_mention includes 'learning', and its advanced answer talks about ramping up. The rubric checks that the word is present, not whether you gave a real example of learning something hard. That is the same gap as strengths: the marker prompts the human, it does not measure you.",
            },
        ],
        "exercise": (
            "Run the lesson unchanged. Add a strength that passes the marker check but is still vague ('I am "
            "good at Python because I like it') and explain why the checker cannot see the difference. Then "
            "rewrite it with a decision and an outcome and compare the two lines."
        ),
        "common_errors": [
            "Listing adjectives ('hard-working, passionate') with no example.",
            "Using a fake weakness such as 'I work too hard' or 'I am a perfectionist'.",
            "Claiming to be perfect under pressure or to have no weaknesses.",
            "Comparing yourself negatively to experienced candidates instead of pricing the gap.",
            "Giving a generic why-hire pitch that ignores the job description.",
            "Letting the strength and the weakness answers contradict each other.",
        ],
        "modifications": [
            "Split the verdict into two dimensions - evidence present, style clean - and print them separately.",
            "Add a length check and report answers that would run over ninety seconds at a normal speaking rate.",
            "Add a marker for a measurable outcome ('reduced', 'from', 'to', a number) and see which answers pass.",
        ],
        "challenge": (
            "Write a rubric with separate evidence and structure dimensions, score ten of your own recorded "
            "answers with it, then have a peer score the same ten blindly. Where do you disagree, and is "
            "the rubric or the peer wrong?"
        ),
        "interview": [
            {"q": "Tell me about a strength and a weakness.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why should we hire you as a fresher?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What is your biggest weakness, and what have you done about it?", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
    "hr-salary-rejection": {
        "depth": "full",
        "intro": (
            "In one sentence: salary is a researched range and total compensation, and rejection is a "
            "feedback signal you convert into the next study task. This lesson covers anchoring, what to "
            "ask instead of a number, a small comparison script and the professional way to handle a no."
        ),
        "what": (
            "Two HR situations. On salary: avoid inventing a number, say you are open and focused on the "
            "opportunity, then give a researched range for the role, city and fresher level if pressed; "
            "separate fixed pay, variable pay and benefits; ask for the company's band. On rejection: ask "
            "for specific feedback, record what was missing, and turn it into a revision plan - without "
            "arguing or sending an emotional reply."
        ),
        "why": (
            "Because both are moments where a prepared process beats improvisation. A number given without "
            "research anchors you low or prices you out, and an emotional reply to a rejection closes the "
            "door for a retry. The record is what turns isolated noes into a pattern you can actually act "
            "on: three rejections at the same stage are a signal, one is noise."
        ),
        "where": [
            "Campus placement salary discussions",
            "Fresher and internship-to-full-time offers",
            "Recruiter calls where the band is not posted",
            "Post-interview feedback emails",
            "Keeping a job-search log across many applications",
        ],
        "how": [
            "Research a range from current postings for the same role, city and level.",
            "Decide your walk-away lower bound before the call.",
            "If asked first, say you are open and ask for the band the role is budgeted for.",
            "If pressed, give a range and separate fixed, variable and benefits.",
            "Never fabricate a competing offer.",
            "After a rejection, wait a day, then ask for one or two specific gaps.",
            "Map each gap to one study task with a date.",
            "Keep a log so repeated gaps become visible.",
        ],
        "tradeoffs": [
            "Anchoring: naming a number first can anchor you low; asking for the band avoids it but can seem evasive if you never answer.",
            "Flexibility vs self-value: openness wins goodwill, but a lower bound you did not think through hurts for a year.",
            "Learning vs pay: a strong mentor may beat a higher fixed number early; only you can price that.",
            "Feedback vs closure: asking costs time and may be ignored, but the log still helps you.",
            "Range width: too wide looks unprepared, too narrow looks inflexible.",
        ],
        "architecture": [
            "research -> range (low, high) + components (fixed, variable, benefits)",
            "conversation -> ask for band -> give range if pressed -> clarify scope (internship or full-time)",
            "rejection -> classify the message -> extract the reason -> one task -> retry",
            "log: company, stage, gap, task, outcome",
        ],
        "worked_example": (
            "The lesson uses an illustrative 4.5-6.0 LPA range. A 4.2 LPA fixed offer is below it, so the "
            "conversation is about the band and the review cycle, not a flat no. A 4.6 + 0.4 offer totals "
            "5.0 and sits inside, so the negotiation moves to learning and reviews. 6.2 + 0.5 is above, so "
            "the first job is to confirm the role scope before celebrating. The three feedback lines map "
            "by keyword: 'system design' to a design outline, 'Python' to a complexity drill, 'retrieval' "
            "to recall@k - one gap, one task, no vague 'study more'."
        ),
        "skeleton": """RESEARCHED = (4.5, 6.0)  # illustrative fresher range, lakhs per year

def compare(fixed, variable=0.0):
    # TODO: total = fixed + variable
    # TODO: below / inside / above the range -> different next question
    ...

TASKS = {
    "system design": "...",
    "python": "...",
    "retrieval": "...",
}

def task_for(feedback):
    # TODO: find the first keyword in the feedback text
    ...

# TODO: print a few offers and a few feedback lines
""",
        "implementation": """RESEARCHED = (4.5, 6.0)  # illustrative fresher range, lakhs per year


def compare(fixed, variable=0.0):
    total = fixed + variable
    if total < RESEARCHED[0]:
        return f"{total:.1f} LPA is below the range: ask about the band and review cycle"
    if total > RESEARCHED[1]:
        return f"{total:.1f} LPA is above the range: confirm the role scope"
    return f"{total:.1f} LPA is inside the range: negotiate on learning and reviews"


for fixed, variable in [(4.2, 0.0), (4.6, 0.4), (6.2, 0.5)]:
    print(compare(fixed, variable))

TASKS = {
    "system design": "write a 5-minute design outline for a RAG service",
    "python": "solve two list/dict problems and explain their complexity",
    "retrieval": "implement recall@k on ten labelled queries",
}


def task_for(feedback):
    text = feedback.lower()
    hits = [task for keyword, task in TASKS.items() if keyword in text]
    return hits[0] if hits else "ask the recruiter for one specific gap and schedule a retry"


for feedback in [
    "Your SQL was good but the system design answer was vague.",
    "We needed stronger Python data structures.",
    "You could not explain how retrieval evaluation works.",
]:
    print(f"{feedback} -> {task_for(feedback)}")""",
        "line_notes": [
            "The range is illustrative: a real range comes from current postings, never from this file.",
            "compare() uses the total, because fixed pay alone understates an offer with variable pay.",
            "Below, inside and above lead to different conversations; below is not a rejection.",
            "The keyword map is triage, not understanding - it only routes a human-written reason to a task.",
            "Dict order decides the first match, so the task order is deliberate.",
            "The fallback is honest: when nothing matches, ask the recruiter instead of inventing a gap.",
        ],
        "expected_output": """4.2 LPA is below the range: ask about the band and review cycle
5.0 LPA is inside the range: negotiate on learning and reviews
6.7 LPA is above the range: confirm the role scope
Your SQL was good but the system design answer was vague. -> write a 5-minute design outline for a RAG service
We needed stronger Python data structures. -> solve two list/dict problems and explain their complexity
You could not explain how retrieval evaluation works. -> implement recall@k on ten labelled queries""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The comparison says an offer is 'inside the range' when the fixed part alone is below it, "
            "because variable pay was added without saying so. Print the components separately and decide "
            "explicitly whether the variable is guaranteed - for total compensation it usually counts, but "
            "a conditional bonus should be shown as conditional. The same class of bug appears in parsing: "
            "a regex that takes the first number from '4.5 - 6 LPA' returns 4.5, the lower bound of a range, "
            "not an offer. Log the raw text next to the parsed number every time."
        ),
        "followups": [
            {
                "q": "What if the interviewer insists you give a number first?",
                "a": "Give a researched range rather than a single number, say it comes from postings for this role and city, and set the lower bound at a figure you would genuinely accept. Then ask for their band. You have answered the question, kept flexibility and avoided anchoring yourself with an invented figure.",
            },
            {
                "q": "How do you handle an offer that is lower than expected?",
                "a": "Look at the whole package: fixed, variable, benefits, learning budget and review cycle. Negotiate on evidence - your projects, the scope of the role - not on emotion, and do not bluff with an offer you do not have. If the gap is structural, it is fair to ask what would change it in six months, or to decline politely.",
            },
            {
                "q": "Why not just accept anything as a fresher?",
                "a": "Because the first salary is also a signal and a habit. Being flexible is not the same as having no floor: you can weigh learning heavily and still have a researched lower bound. Accepting blindly is fine only if you have genuinely decided that the opportunity outweighs the number - which is a decision, not an accident.",
            },
            {
                "q": "What do you do the day after a rejection?",
                "a": "Note the company, stage and any stated reason, ask once for specific feedback, and put one study task on the calendar. Then apply to the next role. The rule is to convert the no into one action: a rejection you only feel is wasted, a rejection you act on is tuition.",
            },
            {
                "q": "How do you know the feedback you got is the real reason?",
                "a": "Often you do not - companies soften reasons. Treat it as a hypothesis: ask for specifics, compare across interviews, and see whether the same gap repeats. If three different interviewers mention SQL depth, believe it; if one vague email says 'not a fit', do not rewrite your whole plan.",
            },
        ],
        "spoken_answer": (
            "On salary, I research a range for the role, city and fresher level, decide my walk-away "
            "number, and in the conversation I say I am open and ask for the band. If pressed I give a "
            "range, not one number, and separate fixed, variable and benefits - I never invent a competing "
            "offer. On rejection, I ask once for specific feedback, record it, and turn each gap into one "
            "study task with a date. The record matters: repeated gaps are a signal, one vague no is noise. "
            "I treat the offer as a conversation and the rejection as tuition."
        ),
        "project_drill": [
            {
                "q": "app/api/routes.py's _parse_salary uses re.search(r'(\\d+(?:\\.\\d+)?)', value). What does it return for 'INR 4.5 - 6 LPA', and what does it miss?",
                "a": "It returns 4.5 - the first number it finds - and ignores the rest. It cannot tell a range from a single number, a stipend from annual CTC, or lakhs from rupees per month. For a display or search helper that is acceptable; for a salary discussion it is exactly the 'number with no context' the topic warns against.",
            },
            {
                "q": "app/recruitment/service.py's _salary_lpa normalises the text and requires lpa, lakhs or l before returning a number. Why is it stricter than _parse_salary?",
                "a": "Because it feeds eligibility filtering - service.py rejects a job when its salary is below salary_min - and a wrong unit is a wrong verdict. Requiring an explicit unit stops '4' in '4 years' from being read as 4 LPA. _parse_salary has a looser contract because it is not deciding anything.",
            },
            {
                "q": "The proj-salary-expectation question in projects.py lists must_mention ['range', 'research', 'flexible', 'fresher', 'total compensation']. Why include 'flexible' if the topic says not to undervalue yourself?",
                "a": "Flexibility is about the package and the role, not about accepting anything. The question's reference answer says to give a range whose lower bound you would genuinely accept, and to separate fixed, variable and benefits. 'Flexible' signals openness; the researched lower bound protects you. The question lists 'I will take anything' as a red flag for exactly this reason.",
            },
            {
                "q": "app/integrations/gmail.py's _status returns 'rejection' when the text contains 'unfortunately' or 'not moving forward'. How would you use that in the rejection half of this topic?",
                "a": "As the trigger for a feedback loop: classify the message, then extract the reason and turn it into one study task. The classifier only labels the message - it does not say why you were rejected. The topic's advice is to ask the recruiter for specifics and keep a record so patterns become visible.",
            },
            {
                "q": "How does the app's salary_min filter differ from the negotiation in the interview?",
                "a": "The filter is a hard yes/no on a parsed number: service.py rejects jobs below the minimum. The interview is a conversation about ranges, scope and total compensation. The same failure appears in both - parsing '4' from text that did not mean 4 LPA - which is why the topic says research before the conversation and give a range, not a single number.",
            },
        ],
        "exercise": (
            "Run the lesson. Change the researched range to (5.0, 7.0) and explain which verdicts change. "
            "Then add a fourth feedback line that matches no task and check that the fallback is shown."
        ),
        "common_errors": [
            "Refusing to discuss salary at all.",
            "Quoting a single number with no research behind it.",
            "Treating one rejection as proof of inability.",
            "Sending an emotional reply to a rejection email.",
            "Fabricating a competing offer to negotiate.",
            "Forgetting variable pay and benefits when comparing offers.",
        ],
        "modifications": [
            "Add a component breakdown (fixed, variable, benefits) and print total compensation separately.",
            "Weight the tasks by how often each gap appears in a list of feedback lines.",
            "Add a walk-away bound and print whether each offer clears it, independently of the range.",
        ],
        "challenge": (
            "Build a rejection log that groups feedback by gap, ranks gaps by frequency, and produces next "
            "week's study plan with one task per repeated gap."
        ),
        "interview": [
            {"q": "What are your salary expectations?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle rejection or failure?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why do you want to join this company?", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
    "gd-input": {
        "depth": "full",
        "intro": (
            "In one sentence: input handling maps raw events to intents, reads edges for one-shot actions, "
            "and buffers presses so a jump is never lost to a bad frame. This lesson covers the input map, "
            "edge detection, jump buffering and coyote time, with a runnable frame simulation."
        ),
        "what": (
            "The input layer sits between the operating system or controller events and gameplay. An action "
            "map binds intents such as jump, fire or pause to many physical inputs - Space, a gamepad button, "
            "a touch region - so gameplay code never mentions key codes. Polling gives the held state and "
            "axis values; events give discrete press and release edges. One-shot actions fire on the press "
            "edge only, and a short buffer keeps a press that arrives slightly early (before landing) or a "
            "jump that arrives slightly late (after leaving a ledge) alive."
        ),
        "why": (
            "Because raw key reads scatter hardware assumptions through the code, break rebinding and "
            "controllers, and cause the classic bugs: a held jump key retriggers every frame, or a press one "
            "frame before landing is dropped and feels unresponsive. Buffering and coyote time make the game "
            "feel fair without changing the physics - the simulation stays strict, the input layer is "
            "forgiving."
        ),
        "where": [
            "A platformer with a jump buffer and coyote time",
            "A fighting game buffering motion inputs",
            "Touch controls mapped onto the same intents as a keyboard",
            "Accessibility remapping and one-handed layouts",
            "Menu navigation, where repeat vs one-shot matters too",
        ],
        "how": [
            "Define intents and bind each to many keys, buttons or axes.",
            "Read events for press and release; poll axes for continuous values.",
            "Compute the press edge as the current held set minus the previous one.",
            "Feed presses into a buffer with a per-frame countdown.",
            "Track how long the player has been airborne for coyote time.",
            "Consume buffer and coyote together to fire once, then reset both.",
            "Keep gameplay code intent-only; rebinding becomes a data change.",
        ],
        "tradeoffs": [
            "Buffer length: longer forgives earlier presses but fires jumps you did not mean; shorter is precise but feels strict.",
            "Coyote time: more feels fair but lets players jump after visibly leaving the ledge.",
            "Polling vs events: polling is simple and frame-coherent; events never miss a press that starts and ends between frames, but need a queue.",
            "Held-state edges vs an event queue: the set difference is one line; a queue is more code and handles double-taps.",
            "Deadzone: too small drifts, too large loses precision.",
            "Buffering everything vs only jump: buffers help discrete actions but can queue unwanted attacks after hitstun.",
        ],
        "architecture": [
            "device: keyboard, gamepad, touch -> raw events and axes",
            "binding table: raw input -> intent",
            "intent state: held, pressed edge, released edge, axis value",
            "buffers: intent -> frames remaining",
            "gameplay: consumes intents; physics owns grounded and velocity",
            "render: unchanged, one frame behind or interpolated",
        ],
        "worked_example": (
            "At frame 0 the press is buffered for 4 frames and the player is grounded, so coyote is 3 and the "
            "jump fires immediately. Frames 1 and 2 hold the key but produce no edge, so nothing re-fires. At "
            "frame 3 the press arrives one frame after leaving the ground: coyote is 2 and the buffer 4, so "
            "the jump still fires - that is coyote time paying for the press. Frame 6 is a normal grounded "
            "jump. Rebinding K after the loop changes only the table; the game code is untouched."
        ),
        "skeleton": """BINDINGS = {"SPACE": "jump", "J": "fire"}

HELD = [
    {"SPACE"}, {"SPACE"}, set(), {"SPACE"}, set(), set(), {"SPACE"}, set(),
]
GROUNDED = [True, True, True, False, False, True, True, True]
BUFFER_FRAMES, COYOTE_FRAMES = 4, 3

previous = set()
jump_buffer = coyote = 0
for frame, (held, grounded) in enumerate(zip(HELD, GROUNDED)):
    pressed = ...                       # TODO: edge = held - previous
    actions = ...                       # TODO: map keys to intents
    jump_buffer = ...                   # TODO: refresh or count down
    coyote = ...                        # TODO: refresh or count down
    if ...:                             # TODO: fire once when both are alive
        print(...)
        ...                             # TODO: consume
    previous = held

# TODO: rebind a key and show that only the table changed
""",
        "implementation": """BINDINGS = {"SPACE": "jump", "J": "fire"}

# held keys per frame; GROUNDED says whether the player can jump this frame
HELD = [
    {"SPACE"}, {"SPACE"}, set(), {"SPACE"}, set(), set(), {"SPACE"}, set(),
]
GROUNDED = [True, True, True, False, False, True, True, True]
BUFFER_FRAMES, COYOTE_FRAMES = 4, 3

previous = set()
jump_buffer = coyote = 0
for frame, (held, grounded) in enumerate(zip(HELD, GROUNDED)):
    pressed = held - previous                      # edge detection
    actions = {BINDINGS[key] for key in pressed if key in BINDINGS}
    jump_buffer = BUFFER_FRAMES if "jump" in actions else max(0, jump_buffer - 1)
    coyote = COYOTE_FRAMES if grounded else max(0, coyote - 1)
    if jump_buffer and coyote:
        print(f"frame {frame}: jump (buffer={jump_buffer}, coyote={coyote})")
        jump_buffer = coyote = 0
    previous = held

BINDINGS["K"] = "jump"    # rebinding changes data, not game code
print("K maps to:", BINDINGS["K"])
print("presses handled without dropping the airborne jump")""",
        "line_notes": [
            "BINDINGS is data: gameplay asks for 'jump', never for SPACE.",
            "HELD is the polled state; the previous set is what makes an edge possible.",
            "held - previous is the set difference: keys down now and not before - holding produces nothing.",
            "The buffer refreshes on a press and counts down every frame, so an early press survives until landing.",
            "Coyote refreshes while grounded and decays in the air, so a late jump still finds ground.",
            "Firing resets both counters so one press cannot jump twice.",
            "The rebinding line at the end shows that the table is the only place hardware names appear.",
        ],
        "expected_output": """frame 0: jump (buffer=4, coyote=3)
frame 3: jump (buffer=4, coyote=2)
frame 6: jump (buffer=4, coyote=3)
K maps to: jump
presses handled without dropping the airborne jump""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The jump fires twice on one press. Print 'pressed' every frame: if you compute it from the "
            "current held set alone, a held key counts as pressed every frame. The fix is to keep the "
            "previous frame's set and subtract. A second variant: the jump is dropped when the player presses "
            "one frame before landing - that is a missing buffer, not a physics bug; add the countdown and "
            "re-run. Test four cases every time: press once, hold, press again, press just before landing and "
            "press just after leaving a ledge."
        ),
        "followups": [
            {
                "q": "Why not read key codes directly in the player class?",
                "a": "Because it couples gameplay to one keyboard, breaks rebinding and controllers, and makes the logic hard to test. Intents are a small indirection: the player asks 'was jump pressed', the input layer answers from whatever device is bound. It also gives you one place to record and replay input.",
            },
            {
                "q": "What is the difference between jump buffering and coyote time?",
                "a": "The buffer remembers the input after the press - it keeps an early jump alive until landing. Coyote time remembers the ground after you leave it - it keeps a late jump alive after walking off. They fix opposite timing errors and combine naturally: buffer the press, extend the ground.",
            },
            {
                "q": "How do you handle multiple events per frame?",
                "a": "Keep an event queue per frame plus pressed and released sets. A held-state diff loses a press and release that happen inside one frame, which matters for double-taps and menus. Discrete actions read the queue; continuous movement reads the latest axis.",
            },
            {
                "q": "Why not make the buffer huge?",
                "a": "It fires stale jumps you did not intend and can queue actions after hitstun, which players experience as the game ignoring then suddenly obeying them. Tune it to feel - usually a few frames at 60 FPS - and test with a real player, not just the numbers.",
            },
            {
                "q": "How do you test input logic?",
                "a": "Record frames of held state plus grounded state, replay them, and assert exactly which frames fired. Add a property: one fire per press. Then replay a real session capture - synthetic traces miss the messy timing that players actually produce.",
            },
        ],
        "spoken_answer": (
            "Input handling is an indirection layer: I bind intents like jump and fire to keys, buttons or "
            "axes, and gameplay only ever asks for the intent. From the polled held state I compute the "
            "press edge by subtracting the previous frame, so holding a key does nothing. One-shot actions go "
            "through a short buffer that refreshes on press and counts down, and jumping also gets coyote "
            "time - a few frames of grace after leaving the ground. When buffer and coyote are both alive the "
            "jump fires once and both are consumed. In the demo three presses produce exactly three jumps, "
            "including one that was pressed just after leaving a ledge, and rebinding a key changes only the "
            "table."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_ui.py's gd-input snippet does buffer = max_buffer if i in jump_pressed else max(0, buffer - 1). Why refresh instead of always decrementing?",
                "a": "A press refreshes the window and a quiet frame ages it. That is what makes an early press survive until landing. Note the snippet uses a set of press frames, so it assumes at most one press per frame - a real event queue can hold several, which is why production code tracks events rather than a set.",
            },
            {
                "q": "The same snippet does if buffer and coyote: ...; buffer = coyote = 0. Why reset both?",
                "a": "To consume the jump. Otherwise the same press fires again next frame while both counters are still non-zero, giving a double jump from one press. Resetting is the cheapest form of an edge: fire once, clear the state that allowed it.",
            },
            {
                "q": "The same snippet does coyote = max_coyote if grounded else max(0, coyote - 1). What does it mean when grounded stays True for several frames?",
                "a": "Coyote stays full while grounded, so leaving the ground always starts from the full window; it only decays in the air. That is why the frame-3 press in this lesson's demo still finds coyote 2: the player left the ground one frame earlier.",
            },
            {
                "q": "app/coach/content/extended.py's gd-input entry says 'Map raw events to intents, not keys'. What breaks with raw key codes?",
                "a": "Rebinding, controllers, touch and tests all break, and every gameplay file ends up depending on the keyboard layout. The intent table costs one lookup and gives one place to swap devices, remap keys or replay recorded input.",
            },
            {
                "q": "app/coach/content/deep_part_z.py's gd-loop lesson lists input latency as a cost of fixed time steps. How does input buffering relate to that?",
                "a": "Fixed steps update at discrete ticks, so a press between ticks waits for the next update; a buffer keeps it alive and coyote covers the opposite case. Buffering does not remove the latency - it prevents the press from being lost, which is the part players actually notice.",
            },
        ],
        "exercise": (
            "Run the lesson unchanged. Then add a press at frame 4 - while airborne with coyote already "
            "gone - and explain why it does not fire immediately but would fire if the player landed within "
            "the buffer window. Add a grounded frame at 6 and check it."
        ),
        "common_errors": [
            "Reading raw key codes in gameplay code.",
            "Treating held state as a press, so a jump repeats every frame.",
            "Forgetting to consume the buffer, causing double jumps.",
            "Buffering every action, so attacks fire after hitstun.",
            "No coyote time, making ledge jumps feel unfair.",
            "Testing only with a keyboard and ignoring the controller or touch layout.",
        ],
        "modifications": [
            "Add a fire action with its own buffer and show two intents buffered independently.",
            "Replace the held-set diff with an event queue and handle a press and release in the same frame.",
            "Add an axis value with a deadzone and print the filtered movement each frame.",
        ],
        "challenge": (
            "Build a small input recorder: capture frames of raw events, replay them through the intent "
            "layer, and assert that the fired jumps are identical to the live run."
        ),
        "interview": [
            {"q": "How do you design input handling in a game?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is a jump buffer and why does it improve feel?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How would you support rebinding and controllers?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "emb-microcontroller": {
        "depth": "full",
        "intro": (
            "In one sentence: a microcontroller is a small computer with flash for code, RAM for data and "
            "memory-mapped registers for peripherals, and everything it does is paid for in clock cycles. "
            "This lesson covers registers and bit masks, the memory map, clock arithmetic and power modes, "
            "with a runnable register simulation."
        ),
        "what": (
            "A microcontroller integrates a CPU, flash, RAM and peripherals on one chip. Registers at fixed "
            "addresses configure each peripheral bit by bit: a direction register, an output register, an "
            "input register. Flash keeps the program across power loss; RAM holds variables and the stack "
            "and is lost on reset. Clock speed turns cycles into time, and power modes gate the clock or shut "
            "down peripherals. There is no operating system unless you add one."
        ),
        "why": (
            "Because embedded bugs are usually about what a register actually means, not about algorithms: "
            "clearing the wrong bit, enabling a pull-up when you meant to drive a level, or busy-waiting "
            "when a timer exists. The three memory regions and the cycle budget explain why 'it runs on my "
            "laptop' says nothing about a 16 MHz chip with 32 KB of RAM."
        ),
        "where": [
            "Blinking an LED",
            "Reading a sensor over a digital pin",
            "A button with a pull-up",
            "Driving a motor through a transistor",
            "A low-power sensor node that sleeps between reads",
        ],
        "how": [
            "Read the datasheet: which register, which bit, which address.",
            "Set the direction before the level.",
            "Use masks: set with |=, clear with &= ~, toggle with ^=.",
            "Keep code and constants in flash; keep mutable data in RAM.",
            "Count cycles for anything time-critical and prefer a timer.",
            "For power, stop the clock and wake on an interrupt.",
        ],
        "tradeoffs": [
            "Bit masks: readable and atomic enough on one register, but read-modify-write races with an ISR - use the peripheral's atomic set/clear registers where available.",
            "Busy-wait: simple and exactly timed, but burns power and blocks the CPU; a timer offloads it but needs configuration.",
            "Higher clock: more work per second and more current; sleep modes reclaim the difference when idle.",
            "Internal pull-up: saves a resistor but is weak; an external resistor gives control over current and noise immunity.",
            "RTOS vs bare loop: scheduling and queues vs determinism and a smaller footprint.",
            "C vs MicroPython: control and footprint vs development speed - MicroPython is not the default.",
        ],
        "architecture": [
            "CPU core + clock tree",
            "flash: program and constants",
            "RAM: variables, stack, heap",
            "peripheral bus: registers at fixed addresses",
            "peripheral: register block -> pin or interface",
            "power controller: clock gating, sleep modes, wake sources",
        ],
        "worked_example": (
            "DDRB and PORTB both become 00100000 (bit 5, value 32) after two writes, and PINB's bit 3 is 1, "
            "so that input reads high. At 16 MHz a 500 ms delay is 8,000,000 cycles: a 4-cycle loop needs "
            "2,000,000 iterations and a 2-cycle loop needs 4,000,000 - the same delay, twice the work. A "
            "timer does it while the CPU sleeps, which is the whole point of configuring a peripheral "
            "instead of spinning."
        ),
        "skeleton": """CLOCK_HZ = 16_000_000
REGS = {"DDRB": 0, "PORTB": 0, "PINB": 0b00001000}

def set_bit(name, bit, on=True):
    # TODO: mask = 1 << bit; set with |, clear with & ~mask
    ...

set_bit("DDRB", 5)      # TODO: direction first
set_bit("PORTB", 5)     # TODO: then the level
# TODO: print both registers in binary and read one pin

delay_ms = 500
# TODO: cycles = clock * ms / 1000; compare loop costs with a timer
""",
        "implementation": """CLOCK_HZ = 16_000_000

# One peripheral, three registers, one byte each (memory-mapped).
REGS = {"DDRB": 0b00000000, "PORTB": 0b00000000, "PINB": 0b00001000}


def set_bit(name, bit, on=True):
    mask = 1 << bit
    REGS[name] = REGS[name] | mask if on else REGS[name] & ~mask


set_bit("DDRB", 5)        # direction: 1 = output
set_bit("PORTB", 5)      # level: 1 = high
print("DDRB :", f"{REGS['DDRB']:08b}")
print("PORTB:", f"{REGS['PORTB']:08b}")
print("pin 5 drives high:", bool(REGS["PORTB"] & (1 << 5)))
print("pin 3 reads high: ", bool(REGS["PINB"] & (1 << 3)))

# Flash keeps the program; RAM keeps the data; registers are the peripherals.
print("program in flash, samples in RAM, DDRB/PORTB are peripheral registers")

# Clock speed turns cycles into time.
delay_ms = 500
cycles_needed = CLOCK_HZ * delay_ms // 1000
print(f"{delay_ms} ms at {CLOCK_HZ // 1_000_000} MHz: {cycles_needed:,} cycles")
for loop_cycles in (4, 2):
    print(f"  busy-wait at {loop_cycles} cycles/loop: {cycles_needed // loop_cycles:,} iterations")
print("  timer + sleep: same delay, CPU stopped")""",
        "line_notes": [
            "REGS is the memory map in miniature: one byte per register, addressed by name.",
            "|= sets the mask; &= ~mask clears only the target bit and leaves the others alone.",
            "Direction comes before level: on an input, a PORT bit means pull-up, not output.",
            ":08b because a register is eight bits and leading zeros show the bit position.",
            "PINB is treated as read-only: it reflects the pin, not what you asked for.",
            "seconds = cycles / clock, so the same delay needs more iterations at a slower clock.",
            "Sleep stops the clock; an interrupt is what wakes the chip.",
        ],
        "expected_output": """DDRB : 00100000
PORTB: 00100000
pin 5 drives high: True
pin 3 reads high:  True
program in flash, samples in RAM, DDRB/PORTB are peripheral registers
500 ms at 16 MHz: 8,000,000 cycles
  busy-wait at 4 cycles/loop: 2,000,000 iterations
  busy-wait at 2 cycles/loop: 4,000,000 iterations
  timer + sleep: same delay, CPU stopped""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The LED never turns on. Check in order: print DDRB - if bit 5 is 0 the pin is an input and "
            "PORTB just enables a pull-up; print PORTB - is the bit set; is the LED wired to ground or to "
            "VCC, that is active high or active low; is the current-limiting resistor present and the pin "
            "within its limit? A register bug and a wiring bug look identical from the code, so print the "
            "register values first, then measure the pin with a meter."
        ),
        "followups": [
            {
                "q": "What is the difference between flash, RAM and registers?",
                "a": "Flash is non-volatile storage for the program and constants; RAM is volatile storage for variables, the stack and buffers; registers are peripheral state at fixed addresses, not general storage. Code runs from flash (or is copied to RAM for speed), data lives in RAM, and hardware is configured through registers.",
            },
            {
                "q": "Why use bit masks instead of assigning whole registers?",
                "a": "Because other bits in the same register belong to other pins or features. A mask changes exactly one bit and preserves the rest; assigning a whole byte silently reconfigures unrelated peripherals. The set/clear/toggle idioms - |=, &= ~, ^= - are the standard vocabulary.",
            },
            {
                "q": "Why set the direction before writing the level?",
                "a": "Because the meaning of the PORT bit depends on the direction: for an output it is the driven level, for an input it enables the pull-up. Direction first makes the level write mean what you intend. Reversing the order can briefly enable a pull-up and then drive the pin.",
            },
            {
                "q": "Why does clock speed matter if the work is the same?",
                "a": "Because time is cycles divided by clock. A lower clock saves power but takes longer; a higher clock finishes sooner but draws more. When the CPU is idle, sleep modes beat both - which is why the delay comparison ends with a timer and a sleeping CPU.",
            },
            {
                "q": "Does a microcontroller run Python?",
                "a": "Not by default - firmware is typically C, C++ or Rust. MicroPython exists and is useful for prototyping, but it costs RAM, flash and speed. The interview-safe answer is that the language depends on what you flash; the constraints of registers and cycles remain either way.",
            },
        ],
        "spoken_answer": (
            "A microcontroller is one chip with a CPU, flash for the program, RAM for data and peripherals "
            "configured through memory-mapped registers. I think in bit masks: set with OR, clear with AND "
            "NOT, toggle with XOR, and I set direction before level because the same PORT bit means "
            "pull-up on an input and driven level on an output. Flash survives power loss, RAM does not, and "
            "registers are the hardware's control panel. Clock speed turns cycles into time - a 500 ms "
            "delay at 16 MHz is eight million cycles - so anything long belongs in a timer with the CPU "
            "asleep. When something fails I print the registers before I touch the wiring."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_cs.py's emb-microcontroller snippet uses self.registers[name] |= mask and &= ~mask. Why not & mask?",
                "a": "& mask would keep only the target bit and clear every other bit in the register; & ~mask clears only the target. That is the difference between changing one bit and destroying the register - the exact bug the topic warns about.",
            },
            {
                "q": "The same snippet prints f\"{mcu.registers['PORTB']:08b}\". Why does the format matter?",
                "a": "A register is eight bits, and binary with leading zeros shows exactly which bit is set. Decimal 32 hides the position; 00100000 does not. When you are debugging a bit, display it in the base you are reasoning in.",
            },
            {
                "q": "The same snippet writes DDRB before PORTB. What happens if you swap them?",
                "a": "On an input, PORTB means pull-up, so you would enable a pull-up and then switch the pin to output - it would drive whatever level the pull-up produced. Direction first makes the level write mean what you intend.",
            },
            {
                "q": "app/coach/content/extended.py's emb-microcontroller entry says 'No operating system is guaranteed'. What follows for your code?",
                "a": "You own the loop and cannot assume threads, a scheduler or a heap. You either write a superloop with interrupts or choose an RTOS deliberately (emb-rtos). Libraries that assume an OS will not run here, and dynamic allocation deserves suspicion.",
            },
            {
                "q": "app/coach/content/deep_part_cd.py's emb-gpio drill says DDR is direction, PORT is output or pull-up and PIN reads the level. How do the three registers split one pin's behaviour?",
                "a": "DDR decides the driver (input or output), PORT is what you write (level or pull-up), and PIN is what the pin actually reads. A pin is not one register but a small interface - and reading PIN is the only way to see the real level rather than your intention.",
            },
        ],
        "exercise": (
            "Run the lesson unchanged. Then clear bit 5 with set_bit('PORTB', 5, False) and add the print "
            "again; explain why DDRB stays 00100000 while PORTB becomes 00000000. Finally change CLOCK_HZ to "
            "8 MHz and check which numbers change and which do not."
        ),
        "common_errors": [
            "Assuming a microcontroller runs Python by default.",
            "Clearing a bit with & mask instead of & ~mask.",
            "Writing the level before the direction.",
            "Treating a register as general-purpose storage.",
            "Using a busy-wait for long delays instead of a timer and sleep.",
            "Confusing the pin's requested level with the level read back.",
        ],
        "modifications": [
            "Add a toggle helper using ^= and blink the pin for three iterations.",
            "Model an input pin with a pull-up and show PORTB enabling it after DDRB is 0.",
            "Add a timer mode that increments a counter in the background and compare it with the busy-wait cost.",
        ],
        "challenge": (
            "Write a tiny register simulator with direction, pull-up and an external button, then run a blink "
            "and a button read through it and explain every bit you write."
        ),
        "interview": [
            {"q": "What is the difference between flash and RAM on a microcontroller?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you set, clear and toggle a GPIO bit safely?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What do clock speed and power modes change?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "emb-power": {
        "depth": "full",
        "intro": (
            "In one sentence: battery life is set by average current - active current times duty cycle plus "
            "sleep current - so the biggest wins are sleeping more, shutting down peripherals and measuring "
            "the board instead of trusting the datasheet. This lesson does the duty-cycle arithmetic in "
            "runnable code."
        ),
        "what": (
            "Average current is active current times duty cycle plus sleep current times the rest. Capacity "
            "in mAh divided by average mA gives hours. Deep sleep, gating peripherals and waking on "
            "interrupts can drop current by orders of magnitude. The datasheet's sleep current is a guide; "
            "the board adds regulators, pull-ups, LEDs and peripherals, so the real number is measured."
        ),
        "why": (
            "Because 'optimise the firmware' is the wrong first move. At half a percent duty the sleep "
            "current can equal the active part, and a single 10k pull-up or always-on LED can outdraw a "
            "sleeping CPU. The arithmetic tells you which knob matters before you spend a day on the wrong "
            "one - and the measurement tells you whether your model of the board is even true."
        ),
        "where": [
            "A sensor node waking every minute",
            "A battery-powered logger",
            "A BLE beacon",
            "A remote control or door sensor",
            "Any device where the battery is smaller than the enclosure allows",
        ],
        "how": [
            "Estimate active current and active time per wake.",
            "Compute the duty cycle: active time divided by period.",
            "Add sleep current times the remaining fraction.",
            "Divide capacity by average current for hours, then days.",
            "List every consumer during sleep: regulator, sensor, pull-ups, LED.",
            "Shut down or power-gate what you can.",
            "Use deep sleep with a timer or interrupt wake.",
            "Measure the board and compare with the datasheet estimate.",
        ],
        "tradeoffs": [
            "Deeper sleep: lower current but longer wake latency and fewer live peripherals.",
            "Waking more often: fresher data but a higher duty cycle.",
            "Faster clock: finishes sooner but draws more - energy is power times time, so measure both.",
            "Battery capacity: nominal mAh shrinks with cold, age and high discharge current.",
            "Datasheet vs board: the datasheet is optimistic; a measurement costs time but is the truth.",
            "Aggressive gating: more complexity and wake bugs for microamps - only after the big items.",
        ],
        "architecture": [
            "load: MCU active current x active time",
            "load: peripherals during wake",
            "sleep: MCU + regulator + peripherals + leakage",
            "duty cycle: active time / period",
            "capacity: mAh -> hours -> days",
            "measurement: meter or shunt in series, logged over one full period",
        ],
        "worked_example": (
            "At 20 mA active and 50 uA sleep, always-on is 20 mA, which is 4.2 days from 2000 mAh. Polling 5% "
            "of the time gives 1.048 mA and 79.6 days; waking 0.5% gives 0.150 mA and 556.5 days. At that "
            "duty, shutting peripherals down from 50 to 10 uA moves 556.5 to 757.9 days, and from 10 to 5 uA "
            "only 757.9 to 793.8 - diminishing returns. The active part (0.100 mA) and sleep part (0.050 mA) "
            "are comparable, which is why both matter."
        ),
        "skeleton": """CAPACITY_MAH = 2000

def average_ma(active_ma, duty, sleep_ma):
    # TODO: active * duty + sleep * (1 - duty)
    ...

def days(average):
    # TODO: capacity / average / 24
    ...

# TODO: print a table for always on, 5% duty and 0.5% duty
# TODO: then vary only the sleep current and explain the diminishing returns
""",
        "implementation": """CAPACITY_MAH = 2000


def average_ma(active_ma, duty, sleep_ma):
    return active_ma * duty + sleep_ma * (1 - duty)


def days(average):
    return CAPACITY_MAH / average / 24


print(f"{'plan':18s} {'avg mA':>8s} {'days':>8s}")
for label, active, duty, sleep in [
    ("always on", 20.0, 1.0, 0.05),
    ("poll every 10 s", 20.0, 0.05, 0.05),
    ("wake every 60 s", 20.0, 0.005, 0.05),
]:
    avg = average_ma(active, duty, sleep)
    print(f"{label:18s} {avg:8.3f} {days(avg):8.1f}")

print("peripheral shutdown at 0.5% duty:")
for sleep in (0.05, 0.01, 0.005):
    print(f"  sleep {sleep * 1000:4.0f} uA: {days(average_ma(20.0, 0.005, sleep)):7.1f} days")

active, duty, sleep = 20.0, 0.005, 0.05
avg = average_ma(active, duty, sleep)
print(f"active part {active * duty:.3f} mA, sleep part {sleep * (1 - duty):.3f} mA")""",
        "line_notes": [
            "duty is the fraction of time active; (1 - duty) is the sleep fraction - forgetting it overcounts sleep.",
            "Average current is a weighted mean, not a sum of the two currents.",
            "hours = capacity / average, and days = hours / 24.",
            "The table changes one variable at a time: duty first, then sleep current.",
            "Microamps are written in mA: 50 uA = 0.05 mA, and unit bugs are the classic error here.",
            "The last line splits the average into its active and sleep parts, which shows where to optimise next.",
        ],
        "expected_output": """plan                 avg mA     days
always on            20.000      4.2
poll every 10 s       1.048     79.6
wake every 60 s       0.150    556.5
peripheral shutdown at 0.5% duty:
  sleep   50 uA:   556.5 days
  sleep   10 uA:   757.9 days
  sleep    5 uA:   793.8 days
active part 0.100 mA, sleep part 0.050 mA""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The predicted battery life is three times the measured life. Check units first (uA vs mA), then "
            "the sleep current: a development board with an LED, a USB-serial chip and a regulator can draw "
            "milliamps in 'sleep', not microamps. Measure across one full period rather than the sleep "
            "instant, and compare the active time with your assumption. If the measurement is worse than "
            "the datasheet, the board is the truth - either gate the extra parts or put the real number in "
            "your plan."
        ),
        "followups": [
            {
                "q": "What is the average current for a 10 ms wake every 10 s at 20 mA, sleeping at 10 uA?",
                "a": "The duty cycle is 0.01 s / 10 s = 0.001. Average = 20 mA x 0.001 + 0.01 mA x 0.999 = 0.02 + 0.00999 = about 0.030 mA. From 2000 mAh that is roughly 2778 days by the ideal formula - a reminder that the formula ignores everything the board does wrong.",
            },
            {
                "q": "Why does a faster clock not always save energy?",
                "a": "Energy is power times time. A faster clock finishes sooner but draws more current, so the product can be similar; what saves energy is not running at all. Sleep modes beat clock tweaks when the CPU is idle, and a faster clock helps when the work is latency-bound.",
            },
            {
                "q": "Where do the biggest sleep-current surprises come from?",
                "a": "Regulators, LEDs, pull-ups, floating pins, USB-serial chips and sensors left powered. A pin configured as a floating input can oscillate and draw current; a pull-up draws whenever the switch is closed to ground. Audit every component on the board, not just the chip.",
            },
            {
                "q": "How do you measure sleep current?",
                "a": "Put a meter or a shunt in series with the battery, use the microamp range, disconnect the debugger and USB, and log current over a full period so the wake spikes average correctly. One reading at an instant will lie to you in either direction.",
            },
            {
                "q": "When is duty cycling the wrong approach?",
                "a": "When you need continuous response, when the wake-up cost is comparable to the idle cost, or when a bigger battery is cheaper than a month of engineering. It is also wrong if the device must react within milliseconds - latency is a requirement, not an afterthought.",
            },
        ],
        "spoken_answer": (
            "Battery life is average current: active current times duty cycle plus sleep current times the "
            "rest. I compute that first, because it tells me whether to sleep more, cut active time or chase "
            "sleep current. In the demo, always-on at 20 mA lasts 4.2 days, 5% duty lasts 79.6 days and 0.5% "
            "lasts 556.5 days. Then I audit what is still powered while asleep - regulator, LED, pull-ups, "
            "sensor - and gate it. Cutting 50 to 10 microamps buys two hundred days, 10 to 5 only thirty-six: "
            "diminishing returns. Finally I measure the board over a full period, because the datasheet is "
            "a guide and the board is the truth."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/mentor_code_cs.py's emb-power snippet computes active_ma * active_fraction + sleep_ma * (1 - active_fraction). Why the (1 - fraction) term?",
                "a": "The fractions must sum to one: the active fraction is the duty cycle and sleep occupies the rest. Omitting it treats sleep as free and overestimates battery life - exactly the kind of quiet formula bug that looks fine until you compare with a measurement.",
            },
            {
                "q": "The same snippet divides capacity_mah by the average. What does that assume?",
                "a": "Constant capacity, constant average current, an ideal battery and no regulator loss or voltage conversion. Real capacity falls with age, cold and load. The number is a plan, not a promise - which is why the topic says to measure the board.",
            },
            {
                "q": "What happens in that snippet at fraction 1.0 and 0.0, and does the code behave?",
                "a": "At 1.0 it is pure active current; at 0.0 pure sleep current. The formula handles both, which is a quick sanity test: if your extremes disagree with common sense, the units or the sleep value are wrong.",
            },
            {
                "q": "app/coach/content/extended.py's emb-power entry says 'shut down unused peripherals'. Why can that beat sleeping the CPU?",
                "a": "Because the CPU may draw microamps in deep sleep while a sensor, regulator or LED draws milliamps. Gating the CPU but leaving the board powered leaves the dominant load untouched - the sleep current in the formula is the whole board, not just the chip.",
            },
            {
                "q": "app/coach/content/mentor_code_cs.py's emb-interrupts snippet makes trigger() only append to a pending list. Why is that the right shape for wake-on-interrupt power design?",
                "a": "The interrupt does the minimum - set a flag - and returns, so the chip can go back to sleep quickly; the main loop does the slow work. A long handler wastes the energy spent waking up and delays everything else.",
            },
        ],
        "exercise": (
            "Run the lesson. Change the sleep current for every plan to 0.005 mA and explain which row moves "
            "most and why. Then set the active current to 10 mA and check whether the active or the sleep "
            "part is dominant at 0.5% duty."
        ),
        "common_errors": [
            "Thinking firmware speed is what matters for battery life.",
            "Forgetting the (1 - duty) factor for sleep.",
            "Mixing microamps and milliamps.",
            "Trusting the datasheet over a measurement of the board.",
            "Leaving an LED, pull-up or sensor powered during sleep.",
            "Optimising microamps before checking the milliamps."
        ],
        "modifications": [
            "Add a wake-time estimate so the duty cycle is computed from milliseconds and a period.",
            "Add a regulator efficiency term and show how it changes the days.",
            "Add a mode that logs measured current samples and averages them over one period."
        ],
        "challenge": (
            "Build a power budget for a sensor node: list every consumer, assign current and time, compute "
            "the days, then cut the budget in half and defend which change you would make first."
        ),
        "interview": [
            {"q": "How would you extend the battery life of an embedded device?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you calculate average current from a duty cycle?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you measure sleep current, and why trust the measurement?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
