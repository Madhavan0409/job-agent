"""Deep-topic blueprints, batch BT: the first behavioural, aptitude, verbal,
logical-reasoning, blockchain-wallets and game-performance entries.

Six full-depth entries, one from each of six tracks. Each follows the
hand-written format in ``deep_topics``: the mechanism, real trade-offs, a
runnable example with its exact output, a debugging case, five answered
follow-ups, a spoken answer and a project drill grounded in this repository.

The implementation snippets are self-contained, standard-library Python. They
are demonstrations of the idea, not production engines: the subject-verb
checker knows the patterns it was taught, and the wallet arithmetic is
textbook RSA rather than secp256k1 ECDSA.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    # ------------------------------------------------------------------
    # Behavioural
    # ------------------------------------------------------------------
    "hr-intro": {
        "depth": "full",
        "intro": (
            "In one sentence: a 60-90 second intro is a small argument - here is who I am now, "
            "here is the evidence that I can do the work, here is why this role - not a "
            "chronological tour of your resume. This lesson gives the structure, a scorer you "
            "can actually run, the traps and the follow-ups."
        ),
        "what": (
            "The first answer of almost every interview: a spoken professional summary of "
            "60-90 seconds that connects your present (study or current work), your past (one "
            "or two proof points) and your future (why this role). It is not a biography and "
            "not a recital of the resume line by line."
        ),
        "why": (
            "It sets the frame for everything after it: the interviewer picks the next question "
            "from what you emphasise. A structured answer signals communication and judgement "
            "before any technical question. Too long and you lose attention, too short and you "
            "give no evidence, and with no role link the interviewer has to guess why you are "
            "there."
        ),
        "where": [
            "The opening of a fresher or campus interview",
            "Switching to a data or AI role",
            "Recruiter screens and career fairs",
            "The 'walk me through your resume' variant",
            "Networking calls that reuse the same 60 seconds",
        ],
        "how": [
            "Decide the one line you want remembered: your role plus your strongest evidence.",
            "Present: who you are now - degree, current work, the thing you are building.",
            "Past: one or two proof points, each with a situation, your action and a result.",
            "Future: why this role and this company, not any role.",
            "Cut everything that is not evidence or a link: hobbies, full history, adjectives.",
            "Time it: at about 150 words per minute, 60-90 seconds is roughly 150-225 words.",
            "Record once, count the words, mark each sentence as present, evidence or link, delete the rest.",
            "Keep a 20-second version for when the interviewer is in a hurry.",
        ],
        "tradeoffs": [
            "Detail vs attention: every extra project dilutes the strongest one; one or two proof points land better than five.",
            "Polish vs honesty: a rehearsed story is smooth but can sound generic; real numbers keep it credible.",
            "Role-specific vs reusable: one tailored version per role is better, but keep a base version so you can adapt in minutes.",
            "Confident vs humble: state what you did plainly, then show the evidence; both bragging and under-selling lose points.",
            "Short vs complete: too short gives the interviewer nothing to ask about; too long invites an interruption.",
            "Fresher vs experienced: without work history the proof points must come from projects, internships and coursework - never invented experience.",
        ],
        "architecture": [
            "content: present (1-2 sentences) -> past evidence (2-3 sentences) -> future link (1-2 sentences)",
            "budget: 150-225 words at about 150 words per minute = 60-90 seconds",
            "delivery: one idea per sentence, no resume chronology",
            "source material: profile facts only - degree, internship, projects, skills you can defend",
            "feedback loop: record -> count -> mark -> cut -> re-record",
        ],
        "worked_example": (
            "The weak answer is 16 words: it says who (a BCA graduate) and a feeling "
            "(passionate), but there is no evidence and no role link, and it speaks for about "
            "6 seconds. The strong answer is 151 words, about 60 seconds at 150 words per "
            "minute: present (MCA student, current tooling), two proof points (the generative AI "
            "internship and shipped projects with a measured habit), and a future link (why this "
            "role). The scorer flags the weak one as too short with only the present part, and "
            "the strong one as length-ok with all three parts present."
        ),
        "skeleton": """PACE_WPM = 150  # a calm speaking pace

CUES = {
    "present": (...),
    "past": (...),
    "future": (...),
}


def review(answer):
    # TODO: count words, find cue hits, compute seconds and a length verdict
    ...


weak = "..."
strong = "..."

for label, answer in (("weak", weak), ("strong", strong)):
    # TODO: print label, seconds, length, hits and missing parts
    ...
""",
        "implementation": """PACE_WPM = 150  # a calm speaking pace

CUES = {
    "present": ("i am", "i currently", "right now", "i work"),
    "past": ("built", "shipped", "interned", "worked on", "led", "project"),
    "future": ("this role", "your team", "looking for", "because"),
}


def review(answer):
    text = answer.lower()
    words = text.split()
    hits = [name for name, cues in CUES.items() if any(cue in text for cue in cues)]
    missing = [name for name in CUES if name not in hits]
    seconds = len(words) / PACE_WPM * 60
    if seconds < 60:
        length = "too short"
    elif seconds > 90:
        length = "too long"
    else:
        length = "ok"
    return hits, missing, round(seconds, 1), length


weak = "I am a hardworking BCA graduate who is passionate about technology and wants to grow."
strong = (
    "I am an MCA student with a BCA background, and I currently build small, tested Python "
    "tools for job search and interview practice. My evidence comes from two places. First, "
    "during my generative AI internship I worked on retrieval-augmented answers over private "
    "documents, where I learned to check retrieval quality before blaming the model. Second, "
    "in my own projects I shipped a RAG document assistant with citations and a job agent "
    "that produces eligibility verdicts with a human approval gate. What I care about is the "
    "measured part: recall before polish, tests before features. I keep a short written log "
    "of what I tried, what the numbers said and what I changed next. I am looking for this role "
    "because it puts that same loop - build, measure, explain - at the centre of the work, "
    "and I would bring the habit of writing down what failed and fixing that first."
)

for label, answer in (("weak", weak), ("strong", strong)):
    hits, missing, seconds, length = review(answer)
    print(f"{label}: {seconds}s ({length}) hit={hits} missing={missing}")""",
        "line_notes": [
            "PACE_WPM documents the assumption: 60-90 seconds only means a word range if you fix a speaking pace.",
            "Cues are checked case-insensitively; this is a heuristic, not an NLP parser.",
            "The length check is separate from the structure check because a well-structured answer can still be too long.",
            "The weak answer scores one of three because 'I am' marks the present but nothing marks evidence or a role link.",
            "The strong answer uses only profile facts - MCA, BCA, the internship, projects - and names a measured habit instead of an adjective.",
            "Printing both examples side by side shows that the fix is structure, not more words.",
        ],
        "expected_output": """weak: 6.0s (too short) hit=['present'] missing=['past', 'future']
strong: 60.4s (ok) hit=['present', 'past', 'future'] missing=[]""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "You rehearse your intro and it feels strong, but interviewers keep replying with "
            "'can you be more specific?' or jumping to a generic question. Diagnose before "
            "rewriting: record it, transcribe it, and label every sentence R (role/now), E "
            "(evidence), L (link) or F (filler). Most failing intros are mostly F: adjectives, "
            "history and 'I am passionate about'. Second, count the words - under 150 leaves the "
            "interviewer too little to probe. Third, check that each evidence sentence names "
            "your action, not just the team's. Fix by cutting F sentences first, then adding one "
            "concrete result to the weakest E. Re-record and compare; do not just edit silently."
        ),
        "followups": [
            {
                "q": "How long should the answer be?",
                "a": "60-90 seconds, roughly 150-225 words at about 150 words per minute. Shorter is acceptable in a rushed screen if it still has present, evidence and link.",
            },
            {
                "q": "I am a fresher - what counts as evidence?",
                "a": "Projects, internship work, coursework with a concrete result, open-source or hackathon work. State what you personally built and what happened; never invent an employer or a metric.",
            },
            {
                "q": "Should I mention hobbies, salary or gaps in the intro?",
                "a": "No. Hobbies only if they support the role, salary when it is asked, and a gap briefly and honestly if it is relevant. The intro is for professional framing.",
            },
            {
                "q": "How do I tailor it for each role?",
                "a": "Keep a base version and change the last part: the role link should name the work this company does, and choose the one proof point most relevant to it. Read the job description and mirror its three main requirements.",
            },
            {
                "q": "What if the interviewer interrupts?",
                "a": "Good - it means they have a thread to pull. Stop, answer their question, and do not try to finish the script. The intro has done its job if it produced a specific question.",
            },
        ],
        "spoken_answer": (
            "I keep my intro to three parts and about a minute. Present: who I am now - an MCA "
            "student with a BCA background, currently building tested Python tools for job search "
            "and interview practice. Past: one or two proof points with my own action and a "
            "result, such as my generative AI internship on retrieval-augmented answers, where I "
            "learned to measure retrieval before blaming the model. Future: why this role, tied "
            "to the work the company actually does. I cut adjectives and resume chronology, and "
            "I time it: at 150 words per minute, a minute is about 150 words. I also keep a "
            "20-second version. The failure modes I watch for are no evidence, no role link, and "
            "claiming a team's result as mine."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/extended.py, hr-intro stores key_points and misconceptions as structured lists. Why is that better than one paragraph of advice?",
                "a": "Each key point maps to one check the answer can be scored against, and each misconception is a distinct failure mode. Structured fields feed the mentor's blueprint, follow-ups and spoken answer without re-parsing prose. A paragraph would be readable but hard to test or reuse consistently.",
            },
            {
                "q": "app/coach/mentor.py's _spoken_answer truncates the model answer to 900 characters. What does that imply for a 60-90 second HR answer?",
                "a": "At 150 words per minute, 90 seconds is about 225 words, which is often more than 900 characters. The stored model answer is a compressed reference, not the full script - the candidate expands it with their own facts. It is also a reminder that the UI is for reading while the interview is spoken.",
            },
            {
                "q": "tests/test_mentor.py requires every topic's blueprint to be non-empty for all its keys. Why does that matter for a behavioural topic?",
                "a": "A behavioural topic has no compiler to catch bad content. The test enforces that project_drill, followups and spoken_answer exist for every slug, so an empty section is a test failure instead of a blank page in front of a candidate.",
            },
        ],
        "exercise": (
            "Run the scorer unchanged. Rewrite the weak answer until it prints 60-90s with all "
            "three parts, keeping only facts from your own profile. Then cut it to 30 seconds "
            "and see which part you had to drop."
        ),
        "common_errors": [
            "Narrating the whole resume in chronological order",
            "Adjectives instead of evidence ('hardworking', 'passionate')",
            "No link to the role, so the interviewer has to ask why you applied",
            "Claiming the team's result as your own",
            "Going past 90 seconds and losing the room",
            "Memorising a script so tightly that an interruption derails you",
        ],
        "modifications": [
            "Lower PACE_WPM to 120 and see which answer becomes 'too long' - practise at the slower pace.",
            "Add a check for filler words (passionate, hardworking, team player) and watch the weak answer score drop.",
            "Add a 'result' cue that requires a number or a concrete outcome in the past section.",
        ],
        "challenge": (
            "Record your real intro, transcribe it, score it with the script, and rewrite it until "
            "it passes at 150 words per minute. Then deliver the same content in 20 seconds "
            "without losing the evidence."
        ),
        "interview": [
            {"q": "Tell me about yourself.", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Walk me through your resume.", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Why should we hire you?", "company": "Accenture", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Aptitude
    # ------------------------------------------------------------------
    "apt-percentage": {
        "depth": "full",
        "intro": (
            "In one sentence: every percentage question gets simpler when you turn it into a "
            "factor - an increase of p% multiplies by (1 + p/100), a decrease by (1 - p/100) - "
            "so successive changes multiply instead of adding. This lesson shows the mechanism, "
            "the reverse direction, runnable code with exact output and the classic traps."
        ),
        "what": (
            "A percentage is a fraction with denominator 100: p% = p/100. 'p% of N' is p/100 x N. "
            "Successive changes compose as factors, and a reverse question divides by the factor "
            "instead of multiplying."
        ),
        "why": (
            "It is the base skill under discounts, interest, data interpretation, salary "
            "negotiation and test scores. The expensive mistakes are applying a rate to the "
            "wrong base and adding successive percentages - both produce plausible but wrong "
            "numbers."
        ),
        "where": [
            "Discounts and marked prices",
            "Salary hikes and negotiation",
            "Data interpretation with shares",
            "Interest and growth rates",
            "Test scores and cut-offs",
        ],
        "how": [
            "Identify the base: the amount the percentage applies to.",
            "Convert the rate to a factor: +p% -> 1 + p/100; -p% -> 1 - p/100.",
            "For one change, multiply the base by the factor.",
            "For successive changes, multiply the factors - never add the percentages.",
            "For a reverse question, divide by the factor instead of multiplying.",
            "For percentage points, subtract the percentages; for relative change, divide the difference by the starting value.",
            "Estimate first (10% is easy), then check the exact answer against the estimate.",
        ],
        "tradeoffs": [
            "Fractions vs decimals: 25% = 1/4 is faster mentally; decimals are better for odd rates and exact arithmetic.",
            "Shortcut formula vs first principles: a + b + ab/100 is fast but easy to misremember; multiplying factors is transparent.",
            "Speed vs checking: in a timed test, estimate first and compute exactly only when the options are close.",
            "Percentage points vs percent: the same number means different things depending on the base, so label each one.",
            "Exact vs approximate: data interpretation often needs an estimate, not three decimals.",
        ],
        "architecture": [
            "base (the amount) -> rate (per hundred) -> factor (multiplier) -> result",
            "successive changes: factor1 x factor2 x ... x base",
            "reverse: result / factor = base",
            "comparison: percentage points = difference; relative percent = difference / start x 100",
        ],
        "worked_example": (
            "Start with 100. A 20% increase gives 120, then a 20% decrease gives 96 - a net -4%, "
            "not 0, because the second 20% applies to 120, a bigger base. The shortcut gives "
            "20 + (-20) + 20 x (-20)/100 = -4. Conversely, after a 25% increase the factor is "
            "1.25, so returning needs a decrease of 1 - 1/1.25 = 20%. And moving from 40% to 50% "
            "is +10 percentage points but +25% relative, because the base was 40."
        ),
        "skeleton": """def pct_of(amount, p):
    # TODO: amount * p / 100
    ...


def change(amount, p):
    # TODO: apply one factor, positive or negative
    ...


def net(a, b):
    # TODO: multiply two factors; never add the percentages
    ...


def reverse(p):
    # TODO: after +p%, what decrease returns to the start?
    ...


# TODO: print examples and compare the shortcut with net
""",
        "implementation": """def pct_of(amount, p):
    return amount * p / 100


def change(amount, p):
    return amount * (1 + p / 100)


def net(a, b):
    return ((1 + a / 100) * (1 + b / 100) - 1) * 100


def reverse(p):
    # After an increase of p%, what decrease returns to the start?
    return (1 - 1 / (1 + p / 100)) * 100


print("15% of 240 =", pct_of(240, 15))
print("240 increased by 15% =", change(240, 15))
print("+20% then -20% =", round(net(20, -20), 2), "%")
print("shortcut: 20 + (-20) + 20*(-20)/100 =", 20 + (-20) + 20 * (-20) / 100)
print("after +25%, decrease needed =", round(reverse(25), 2), "%")
print("check:", round(change(change(100, 25), -reverse(25)), 2))
print("40% to 50%: +10 points, but", round((50 - 40) / 40 * 100, 2), "% relative")""",
        "line_notes": [
            "pct_of and change are the same idea: a percentage is a multiplication.",
            "net multiplies the two factors; the short formula is just the expansion of that product.",
            "reverse divides, which is why a +25% move needs a -20% move to undo it.",
            "The shortcut line is computed by hand in the expression so it can be compared with net.",
            "Percentage points and relative percent are printed together to show they answer different questions.",
            "Rounding happens only at display time; the underlying values stay exact.",
        ],
        "expected_output": """15% of 240 = 36.0
240 increased by 15% = 276.0
+20% then -20% = -4.0 %
shortcut: 20 + (-20) + 20*(-20)/100 = -4.0
after +25%, decrease needed = 20.0 %
check: 100.0
40% to 50%: +10 points, but 25.0 % relative""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate prices an item: '20% discount, then 10% tax' and computes "
            "100 - 20 + 10 = 90. The exact answer is 100 x 0.8 x 1.1 = 88, because the tax "
            "applies to the discounted price, not the original. Diagnose by naming the base for "
            "each step before computing. Second common case: 'the price rose 20% then fell 20%, "
            "so it is unchanged' - false, the fall applies to the larger amount. Write the "
            "factor chain, check the final factor, and only then compare with the options."
        ),
        "followups": [
            {
                "q": "Why is a 20% rise then a 20% fall not zero?",
                "a": "The second percentage applies to the risen value, a larger base: 1.2 x 0.8 = 0.96. Losing 20% of 120 is 24, more than the 20 gained.",
            },
            {
                "q": "Where does a + b + ab/100 come from?",
                "a": "Expand the factors: (1 + a/100)(1 + b/100) = 1 + (a + b)/100 + ab/10000. Subtracting 1 and multiplying by 100 gives a + b + ab/100.",
            },
            {
                "q": "What is the difference between a percent and a percentage point?",
                "a": "A percentage point is the absolute difference between two percentages; a percent is relative to the base. 40% to 50% is +10 points but +25%.",
            },
            {
                "q": "How do you reverse a percentage change?",
                "a": "Divide by the factor: original = final / (1 + p/100). For a +25% change that is /1.25, so a -20% move undoes it.",
            },
            {
                "q": "Which is faster in an exam: fractions or decimals?",
                "a": "Fractions for familiar rates (20% = 1/5, 25% = 1/4, 12.5% = 1/8), decimals when the options are close or the rate is odd. Estimate first to eliminate options.",
            },
        ],
        "spoken_answer": (
            "A percentage is a fraction of 100, so I treat every change as a multiplier: +p% is "
            "1 + p/100 and -p% is 1 - p/100. That makes successive changes a product, never a "
            "sum - a 20% rise then a 20% fall is 1.2 x 0.8 = 0.96, a 4% loss, because the second "
            "percentage applies to a bigger base. For reverse questions I divide by the factor: "
            "after +25% I need -20% to get back. I keep percentage points separate from relative "
            "percent, because 40% to 50% is 10 points but 25% relative. In an exam I estimate "
            "with easy fractions first, then compute exactly only if the options are close, and "
            "I always name the base before multiplying."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/aptitude.py each question stores options and correct_index instead of only the answer text. Why?",
                "a": "The quiz page renders the options and grades by comparing the chosen index with correct_index; text alone would force string matching and break when options are reordered. It also keeps the explanation attached to the question.",
            },
            {
                "q": "app/coach/routes.py grades an aptitude attempt with chosen_index == question.correct_index. Why compare indices rather than option text?",
                "a": "The index is the identity of the option; text can be duplicated or reformatted. It also makes 'not answered' explicit as None instead of an empty string.",
            },
            {
                "q": "Why does aptitude.py keep common_wrong answers next to the explanation?",
                "a": "Distractors encode the likely mistake - applying a percent to the wrong base, adding successive changes - so the explanation can address the specific error instead of repeating the solution.",
            },
        ],
        "exercise": (
            "Run the code. Then change the second change to a 25% discount and predict the net "
            "before running. Finally, find the decrease that undoes a +60% rise."
        ),
        "common_errors": [
            "Adding successive percentages instead of multiplying factors",
            "Applying a discount or a tax to the wrong base",
            "Confusing percentage points with percent",
            "Assuming +p% then -p% returns to the start",
            "Rounding in the middle of a chain",
        ],
        "modifications": [
            "Replace the hard-coded shortcut with a function derived from the factors and assert they agree.",
            "Add a reverse function for a decrease and test that change(change(100, 25), -20) is 100.",
            "Use Fraction from the standard library to show the exact -4% instead of a float.",
        ],
        "challenge": (
            "Build a small discount calculator: marked price, two successive discounts, then "
            "tax, reporting both the final price and the total percentage change. Verify it "
            "with factors."
        ),
        "interview": [
            {"q": "A price rises 20% then falls 20%. What is the net change?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "How do you reverse a 25% increase?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "How is this used in data interpretation?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Verbal
    # ------------------------------------------------------------------
    "verbal-subject-verb": {
        "depth": "full",
        "intro": (
            "In one sentence: the verb agrees with the head of the subject, not with the noun "
            "nearest to it - so the skill is stripping away the phrase between them before "
            "choosing is/are or has/have. This lesson turns that into a rule you can run."
        ),
        "what": (
            "Subject-verb agreement: a singular subject takes a singular verb (is, was, has, "
            "goes), a plural subject takes a plural verb (are, were, have, go). The hard part is "
            "finding the real subject in a sentence with distractors, inversions and special "
            "determiners."
        ),
        "why": (
            "It is the most visible grammar error in essays, documentation and cover letters, "
            "and verbal sections test it directly. It also trains a general skill: locating the "
            "head of a phrase instead of trusting proximity."
        ),
        "where": [
            "Proofreading an essay or a cover letter",
            "Reviewing documentation and release notes",
            "Aptitude and verbal rounds",
            "Code comments and commit messages",
            "Editing a report before it goes out",
        ],
        "how": [
            "Find the verb first.",
            "Ask who or what performs it - that is the subject.",
            "Strike out prepositional phrases between the subject and the verb.",
            "Find the head noun of what remains.",
            "Apply the special rules: one of the + plural noun -> singular; the number of X -> singular; a number of X -> plural; each/every/either/neither -> singular.",
            "For 'there is/are', the real subject comes after the verb.",
            "Collective nouns are usually singular (the team is).",
            "For compound subjects with 'and', decide whether the items are one unit.",
        ],
        "tradeoffs": [
            "Rule vs ear: your ear is right for simple sentences and wrong exactly where tests put the distractor; use the rule when editing and the ear for flow.",
            "Strictness vs natural usage: collective nouns take singular in American usage and often plural in British; pick one convention per document.",
            "Speed vs accuracy: reading backwards from the verb is slower but more reliable than reading forwards and trusting the nearest noun.",
            "Formal vs conversational: agreement matters in writing; in speech, self-correction is normal.",
        ],
        "architecture": [
            "sentence -> verb -> subject phrase -> remove modifiers -> head noun -> number -> agreement check",
            "special determiners override the head noun's surface form",
            "inversion moves the subject after the verb",
        ],
        "worked_example": (
            "The checker reads five sentences. 'One of the servers are down' has the head 'one' "
            "(singular) behind the plural distractor 'servers', so 'are' is wrong. 'Each of the "
            "candidates have a test' is singular because each is singular. 'The number of "
            "applications are rising' is singular, while 'A number of candidates is waiting' is "
            "plural - the same word number, two senses. 'There are several reasons' is correct "
            "because the real subject follows the verb: several reasons."
        ),
        "skeleton": """VERB_NUMBER = {
    "is": "singular", "are": "plural",
    "was": "singular", "were": "plural",
    "has": "singular", "have": "plural",
}
SWAP = {"is": "are", "are": "is", "was": "were", "were": "was", "has": "have", "have": "has"}


def head_of(phrase):
    # TODO: cut the phrase at the first preposition
    ...


def analyse(subject):
    # TODO: special determiners first, then the head noun
    ...


def check(sentence):
    # TODO: find the verb, handle 'there' inversion, return subject, verb, expected, rule
    ...


# TODO: print each sentence with OK/FIX
""",
        "implementation": """VERB_NUMBER = {
    "is": "singular", "are": "plural",
    "was": "singular", "were": "plural",
    "has": "singular", "have": "plural",
}
SWAP = {"is": "are", "are": "is", "was": "were", "were": "was", "has": "have", "have": "has"}

PREPOSITIONS = {"of", "for", "in", "on", "with", "from", "by", "at", "to"}


def head_of(phrase):
    words = phrase.split()
    for i, word in enumerate(words):
        if word in PREPOSITIONS:
            words = words[:i]
            break
    return words[-1] if words else ""


def analyse(subject):
    s = " ".join(subject.lower().split())
    if s.startswith("one of the"):
        return "singular", "one of the + plural noun takes a singular verb"
    if s.startswith("the number of"):
        return "singular", "the number of X takes a singular verb"
    if s.startswith("a number of"):
        return "plural", "a number of X means several, so plural"
    first = s.split()[0]
    if first in {"each", "every", "either", "neither"}:
        return "singular", f"{first} is singular"
    head = head_of(s)
    if head.endswith("s") and not head.endswith("ss"):
        return "plural", f"head noun {head} is plural"
    return "singular", f"head noun {head} is singular"


def check(sentence):
    words = sentence.lower().rstrip(".").split()
    for i, word in enumerate(words):
        if word in VERB_NUMBER:
            before, after = words[:i], words[i + 1:]
            inverted = before == ["there"]
            subject = after if inverted else before
            number, rule = analyse(" ".join(subject))
            expected = word if VERB_NUMBER[word] == number else SWAP[word]
            return " ".join(subject), word, expected, rule
    return "", "", "", "no known verb"


SENTENCES = [
    "One of the servers are down.",
    "Each of the candidates have a test.",
    "The number of applications are rising.",
    "A number of candidates is waiting.",
    "There are several reasons for the delay.",
]

for sentence in SENTENCES:
    subject, verb, expected, rule = check(sentence)
    verdict = "OK " if verb == expected else "FIX"
    print(f"{verdict} {subject:<24} {verb} -> {expected:<4} {rule}")""",
        "line_notes": [
            "The verb table defines number per form, so the checker never guesses from the ending.",
            "head_of cuts the phrase at the first preposition: 'several reasons for the delay' becomes 'several reasons'.",
            "The special cases come before the generic head rule because they override it.",
            "Inversion is handled by moving the subject to the words after 'there'.",
            "SWAP finds the correct form of the same verb rather than changing tense.",
        ],
        "expected_output": """FIX one of the servers       are -> is   one of the + plural noun takes a singular verb
FIX each of the candidates   have -> has  each is singular
FIX the number of applications are -> is   the number of X takes a singular verb
FIX a number of candidates   is -> are  a number of X means several, so plural
OK  several reasons for the delay are -> are  head noun reasons is plural""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A draft says 'There is several reasons for the delay.' Read from the verb "
            "backwards: 'there' is not the subject, it is a placeholder; the subject follows the "
            "verb - several reasons - and it is plural, so 'there are'. The same trap appears in "
            "'The number of applications are rising' (head: number, singular) and 'A number of "
            "candidates is waiting' (sense: several, plural). Diagnose by boxing the subject, "
            "striking the prepositional phrase, and only then reading the verb. Do not fix by "
            "ear: 'there is several reasons' sounds wrong, but 'one of the servers are' sounds "
            "fine to many people."
        ),
        "followups": [
            {
                "q": "Is 'the team are' wrong?",
                "a": "Usually yes in American usage; British English often treats collective nouns as plural when the members act individually. Choose one convention and be consistent.",
            },
            {
                "q": "What about 'none of them is/are'?",
                "a": "Both are defensible: formal style often treats none as singular, modern usage often as plural. In a test, follow the head noun or the nearest noun as the paper expects.",
            },
            {
                "q": "How is 'data' treated?",
                "a": "As a plural in formal scientific writing (the data are), as a mass noun in everyday usage (the data is). Match the register.",
            },
            {
                "q": "What about subjects joined by 'and'?",
                "a": "Normally plural (the manager and the engineer are), unless the two nouns name one thing or idea (bread and butter is).",
            },
            {
                "q": "What is the fastest editing trick?",
                "a": "Cover the phrase between the subject and the verb with your finger, read the sentence, then uncover it. The verb that sounds right with the shortened sentence is usually right.",
            },
        ],
        "spoken_answer": (
            "Agreement is about finding the real subject. I locate the verb, ask who or what "
            "performs it, and strike out the prepositional phrases in between - the noun nearest "
            "the verb is often a distractor. Then I apply the special cases: one of the servers "
            "is, each of the candidates has, the number of applications is, but a number of "
            "candidates are, because 'a number of' means several. With 'there is/are' I look "
            "after the verb for the real subject. Collective nouns I treat as singular unless the "
            "members act individually. Finally I read the shortened sentence aloud, because my "
            "ear is a good check once the distractor is gone."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/verbal.py the topic stores rules such as 'One of the + plural noun -> singular verb'. Why phrase the rule as a pattern instead of 'be careful with agreement'?",
                "a": "A pattern is checkable: you can apply it to a sentence and decide. The module also pairs each rule with a common wrong answer, which is exactly what a quiz needs to build distractors.",
            },
            {
                "q": "app/coach/content/__init__.py's validate() rejects an aptitude question with an invalid correct_index. How does that protect a verbal quiz?",
                "a": "It guarantees every question can be graded and every index points at a real option; a bad index would crash the quiz page or silently mark correct answers wrong.",
            },
            {
                "q": "Verbal questions go through the same quiz route as aptitude (kind='verbal'). Why share the grading code?",
                "a": "The data shape is identical - options plus correct_index - so one grader serves both. Duplicating it would let the two tracks drift apart.",
            },
        ],
        "exercise": (
            "Run the checker. Add 'The team are ready.' and 'There is several reasons.' and "
            "explain each verdict. Then add a sentence where the nearest noun and the head noun "
            "disagree and check that the checker ignores the nearest one."
        ),
        "common_errors": [
            "Agreeing with the nearest noun instead of the head subject",
            "Treating 'a number of' like 'the number of'",
            "Forgetting that 'there is/are' looks forward",
            "Changing tense instead of number when fixing a verb",
            "Editing a sentence whose meaning you have not understood",
        ],
        "modifications": [
            "Add the collective-noun rule and a sentence with 'team'.",
            "Handle 'neither ... nor' by letting the noun after 'nor' decide, and explain why proximity is the convention there.",
            "Return a list of all verbs in the sentence instead of stopping at the first.",
        ],
        "challenge": (
            "Write ten sentences that each contain a distractor phrase, a special determiner or "
            "an inversion, then check them by hand and with the checker. Explain every "
            "disagreement between your hand answer and the script."
        ),
        "interview": [
            {"q": "Choose the correct verb: 'One of the servers ___ down.'", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Why is 'a number of' plural but 'the number of' singular?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Logical reasoning
    # ------------------------------------------------------------------
    "lr-syllogisms": {
        "depth": "full",
        "intro": (
            "In one sentence: a syllogism is valid only if the conclusion is true in every "
            "diagram that satisfies the premises - one plausible picture is not a proof. This "
            "lesson makes that definition runnable and shows the counterexample habit."
        ),
        "what": (
            "A syllogism gives two or more categorical statements (all/no/some) as premises and "
            "asks whether a conclusion necessarily follows. In set terms: all A are B means A is "
            "a subset of B; no A is B means they are disjoint; some A are B means the "
            "intersection is non-empty."
        ),
        "why": (
            "It separates 'possible' from 'necessary', which is the core of logical-reasoning "
            "questions and of real argument analysis: a conclusion that is merely consistent "
            "with the evidence is not established by it. It also trains you to look for the "
            "counterexample instead of the confirming picture."
        ),
        "where": [
            "Aptitude and placement rounds",
            "Analysing an argument in a code review",
            "Checking whether a spec's guarantee follows from its rules",
            "Spotting a hasty generalisation in a report",
        ],
        "how": [
            "Translate each statement into a set relation.",
            "Draw the most permissive diagram, not the most natural one.",
            "Ask whether the conclusion can fail in some diagram that satisfies every premise.",
            "If you find one counterexample, the conclusion does not follow.",
            "If no counterexample exists over all possible diagrams, it follows.",
            "Answer 'only I follows' questions by testing each conclusion separately.",
        ],
        "tradeoffs": [
            "Venn diagrams are fast and intuitive but easy to under-draw; exhaustive enumeration is complete but only practical for tiny universes.",
            "Formal 'some' means at least one, possibly all - not 'some but not all' as in everyday speech.",
            "Strict validity vs plausibility: a conclusion can be valid from false premises; validity is about the shape, not the truth.",
            "Exhaustive search costs 2^(classes x elements), so the demo universe is deliberately tiny.",
        ],
        "architecture": [
            "universe: a few labelled elements",
            "each class: a subset of the universe",
            "a model: one assignment of subsets to classes",
            "premises: constraints that a model must satisfy",
            "conclusion follows iff every satisfying model also satisfies it",
            "counterexample: a satisfying model that does not",
        ],
        "worked_example": (
            "With four elements, 'All A are B; All B are C => All A are C' has no "
            "counterexample (subset is transitive), so it follows. 'All A are B; No B is C => "
            "No A is C' also follows. But 'Some A are B => All A are B' fails: the model "
            "A=[2, 3], B=[3] satisfies the premise (3 is in both) and violates the conclusion. "
            "The fourth case, 'All A are B; Some A are C => Some B are C', follows because the "
            "element in A and C must also be in B."
        ),
        "skeleton": """from itertools import product

UNIVERSE = (0, 1, 2, 3)
CLASSES = ("A", "B", "C")


def subsets():
    # TODO: every subset of the universe
    ...


def holds(statement, model):
    # TODO: all -> subset, no -> disjoint, some -> non-empty intersection
    ...


def models(premises):
    # TODO: every assignment of subsets to classes satisfying the premises
    ...


def counterexample(premises, conclusion):
    # TODO: return the first satisfying model that violates the conclusion
    ...


CASES = [
    ([("all", "A", "B"), ("all", "B", "C")], ("all", "A", "C")),
]

for premises, conclusion in CASES:
    # TODO: print FOLLOWS or DOES NOT FOLLOW with the counterexample
    ...
""",
        "implementation": """from itertools import product

UNIVERSE = (0, 1, 2, 3)
CLASSES = ("A", "B", "C")


def subsets():
    for bits in product((0, 1), repeat=len(UNIVERSE)):
        yield frozenset(x for x, bit in zip(UNIVERSE, bits) if bit)


def holds(statement, model):
    kind, left, right = statement
    L, R = model[left], model[right]
    if kind == "all":
        return L <= R
    if kind == "no":
        return not (L & R)
    return bool(L & R)  # some


def models(premises):
    for combo in product(list(subsets()), repeat=len(CLASSES)):
        model = dict(zip(CLASSES, combo))
        if all(holds(p, model) for p in premises):
            yield model


def counterexample(premises, conclusion):
    for model in models(premises):
        if not holds(conclusion, model):
            return model
    return None


def say(statement):
    kind, left, right = statement
    return {"all": f"All {left} are {right}",
            "no": f"No {left} is {right}",
            "some": f"Some {left} are {right}"}[kind]


CASES = [
    ([("all", "A", "B"), ("all", "B", "C")], ("all", "A", "C")),
    ([("all", "A", "B"), ("no", "B", "C")], ("no", "A", "C")),
    ([("some", "A", "B")], ("all", "A", "B")),
    ([("all", "A", "B"), ("some", "A", "C")], ("some", "B", "C")),
]

for premises, conclusion in CASES:
    premise_text = "; ".join(say(p) for p in premises)
    bad = counterexample(premises, conclusion)
    if bad is None:
        print(f"{premise_text} => {say(conclusion)}: FOLLOWS")
    else:
        shown = ", ".join(f"{k}={sorted(v)}" for k, v in bad.items())
        print(f"{premise_text} => {say(conclusion)}: DOES NOT FOLLOW ({shown})")""",
        "line_notes": [
            "The universe is small because the check is exhaustive: 16 subsets per class, 4096 models for three classes.",
            "holds encodes the three statement types directly as set operations.",
            "models yields every assignment satisfying the premises - including odd ones, which is the point.",
            "counterexample returns the first failing model in a deterministic order, so the output is stable.",
            "'Follows' is the absence of a counterexample over all models, not the presence of an example.",
        ],
        "expected_output": """All A are B; All B are C => All A are C: FOLLOWS
All A are B; No B is C => No A is C: FOLLOWS
Some A are B => All A are B: DOES NOT FOLLOW (A=[2, 3], B=[3], C=[])
All A are B; Some A are C => Some B are C: FOLLOWS""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A student says 'Some A are B, so all A are B' because the first diagram they drew "
            "put A inside B. Diagnose: ask them to draw another diagram that still satisfies the "
            "premise - A and B overlapping but A not contained in B - and the conclusion "
            "collapses. The script makes this explicit by searching all models: it finds "
            "A=[2, 3], B=[3]. The fix is procedural: never conclude from one diagram; try to draw "
            "a counterexample first, and only say 'follows' when every attempt fails."
        ),
        "followups": [
            {
                "q": "Does 'some A are B' exclude 'all A are B'?",
                "a": "No. In formal logic 'some' means at least one; the case where all A are B still satisfies it. That is why 'some -> all' is invalid but 'all -> some' is valid when A is non-empty.",
            },
            {
                "q": "Why does the empty set matter?",
                "a": "It is a legal class. 'All A are B' is vacuously true when A is empty, which can satisfy premises in a way that breaks a conclusion expecting an element to exist.",
            },
            {
                "q": "What does it mean if the premises are false in the real world?",
                "a": "Nothing about validity: the argument form can still be valid. Validity guarantees only that true premises would force the conclusion.",
            },
            {
                "q": "How do you answer 'only I and II follow' questions?",
                "a": "Test each conclusion independently, record follows/does not follow, then match the option that lists exactly those. Never let one conclusion influence another.",
            },
            {
                "q": "Why not just use Venn diagrams?",
                "a": "They are faster for two classes but easy to under-draw: you must draw the most permissive diagram for each relation. Enumeration proves that no counterexample exists; a diagram only sketches.",
            },
        ],
        "spoken_answer": (
            "A syllogism asks whether a conclusion must be true whenever the premises are. I "
            "translate each statement into a set relation - all A are B means A is inside B, no "
            "A is B means they are disjoint, some A are B means the intersection is non-empty - "
            "and then I try to build a counterexample. One diagram that makes the conclusion "
            "true proves nothing; a single diagram that satisfies the premises and breaks the "
            "conclusion proves it invalid. In the demo I enumerate every subset assignment for "
            "three classes in a four-element universe, so 'follows' is literally the absence of a "
            "counterexample. The distinction I watch most is possible versus necessary, and the "
            "word 'some', which in logic allows 'all'."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/logical_reasoning.py the lr-syllogisms topic says a conclusion follows only if true in every diagram. Why is that wording important?",
                "a": "It is the definition of validity, and it rules out the most common error - accepting a conclusion because one diagram makes it true. The questions in the same file test that distinction.",
            },
            {
                "q": "validate() in app/coach/content/__init__.py checks that every aptitude question has at least two options and a valid correct_index. How does that relate to an 'only I follows' question?",
                "a": "Each choice (I only, II only, both, neither) is one option with one correct index; the validator guarantees the answer key points at an existing option, which is exactly the 'only I follows' answer encoded as data.",
            },
            {
                "q": "The quiz route grades by index, not by text. Why does that matter for long 'only I follows' options?",
                "a": "The options are long and similar; index equality is unambiguous, while text matching would be fragile to whitespace and wording changes.",
            },
        ],
        "exercise": (
            "Run the code. Change the third case's premise to 'All A are B' and predict whether "
            "'All A are B' follows before running. Then add a case where the conclusion is "
            "possible but not necessary and explain the output."
        ),
        "common_errors": [
            "Accepting a conclusion because one diagram supports it",
            "Treating 'some' as 'some but not all'",
            "Forgetting the empty-set case",
            "Confusing a valid argument with a true conclusion",
            "Testing conclusions in sequence and letting an earlier one bias the next",
        ],
        "modifications": [
            "Add a fourth class D and measure how the number of models grows.",
            "Add 'some A are not B' as a new statement type and implement its set condition.",
            "Print whether the conclusion is possible (true in at least one model) as well as necessary.",
        ],
        "challenge": (
            "Take five 'only I follows' questions from a test paper, encode them as premises and "
            "conclusions, and verify your answer key with the script. Explain any question where "
            "your first instinct was wrong."
        ),
        "interview": [
            {"q": "Statements: All A are B. Some A are C. Conclusions: I. Some B are C. II. All B are A. Which follows?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Why does 'some A are B' not imply 'all A are B'?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Blockchain
    # ------------------------------------------------------------------
    "bc-wallets-keys": {
        "depth": "full",
        "intro": (
            "In one sentence: a wallet does not hold coins - it holds keys - and the chain holds "
            "balances; the private key signs, the public key verifies, and the address is derived "
            "from the public key. This lesson shows the mechanism with runnable code, the "
            "approval risk and the follow-ups."
        ),
        "what": (
            "A wallet is key-management software or hardware. A keypair is a private key "
            "(secret) and a public key derived from it. An address is a short identifier derived "
            "from the public key that others use to send funds. A seed phrase encodes the entropy "
            "from which keys are derived, so it is the master backup. Approvals are on-chain "
            "permissions that let another address spend your tokens."
        ),
        "why": (
            "Whoever holds the private key controls the funds: there is no password reset. "
            "Understanding the split - keys sign, addresses receive, the chain holds balances - "
            "explains custody risk and phishing approvals, and why a seed phrase must never be "
            "typed into a website."
        ),
        "where": [
            "Signing a transfer",
            "Revoking an unlimited token approval",
            "Setting up a hardware wallet",
            "Backing up and restoring from a seed phrase",
            "Telling exchange custody apart from self-custody",
        ],
        "how": [
            "Generate entropy and encode it as a seed phrase (the backup).",
            "Derive the private key from the seed, then the public key from the private key.",
            "Derive the address from the public key and share only the address.",
            "To send: build a transaction, hash it, sign the hash with the private key, broadcast it.",
            "Nodes verify the signature with the public key, then check balance and nonce.",
            "To approve: sign an approval transaction naming a spender and an allowance; the spender can then pull up to that allowance.",
            "To revoke: send another approval with allowance zero and verify it.",
        ],
        "tradeoffs": [
            "Self-custody vs exchange: you control the key (and the loss), or someone else controls it (and can freeze it or be hacked).",
            "Hot vs cold: a hot wallet is convenient and online; a cold wallet is safer and slower.",
            "Seed backup vs social recovery: a written seed is simple and permanent (and can be stolen); recovery schemes are safer to lose but add complexity.",
            "Approvals vs signing every transfer: approvals enable contracts and are convenient, but an unlimited approval is a standing risk.",
            "Convenience vs verification: a hardware wallet screen forces you to read the address, which blocks most malware.",
            "One key per chain vs one seed for many: convenience versus a single point of failure.",
        ],
        "architecture": [
            "entropy -> seed phrase -> seed -> derivation path -> private key -> public key -> address",
            "wallet app -> signer (software or hardware) -> signature -> node/broadcaster",
            "chain state: balances, nonces, allowances(spender, amount)",
            "approval flow: owner signs approve(spender, amount); spender calls transferFrom; revoke sets amount 0",
        ],
        "worked_example": (
            "The demo derives a toy keypair from a seed, prints the address, signs a transaction, "
            "and verifies it with the public key only. Changing the amount makes verification "
            "fail, and adding 1 to the signature makes it fail too - the two ways a transaction "
            "can be tampered with. A different seed gives a different address, which is why the "
            "seed phrase is the backup: an address cannot be reversed into keys. The RSA "
            "arithmetic is real but textbook-only; real wallets use secp256k1 ECDSA and add "
            "padding, so this code must never touch real funds."
        ),
        "skeleton": """import hashlib
from math import gcd

# Toy textbook RSA. Real wallets use secp256k1 ECDSA.


def is_prime(n):
    ...


def next_prime(n):
    ...


def keypair(seed):
    # TODO: hash the seed, pick two primes, choose e and compute d
    ...


def address(public_key):
    # TODO: one-way derivation from the public key
    ...


def sign(message, private_key):
    ...


def verify(message, signature, public_key):
    ...


# TODO: derive, print the address, sign, verify, tamper, second seed
""",
        "implementation": """import hashlib
from math import gcd

# Toy textbook RSA. Real wallets use secp256k1 ECDSA (Bitcoin, Ethereum).


def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def next_prime(n):
    while not is_prime(n):
        n += 1
    return n


def keypair(seed):
    digest = int(hashlib.sha256(seed.encode()).hexdigest(), 16)
    p = next_prime(100 + digest % 400)
    q = next_prime(600 + digest % 400)
    phi = (p - 1) * (q - 1)
    e = 3
    while gcd(e, phi) != 1:
        e += 2
    return (p * q, e), (p * q, pow(e, -1, phi))


def address(public_key):
    # Toy stand-in. Bitcoin hashes the key with SHA-256 then RIPEMD-160;
    # Ethereum uses the last 20 bytes of Keccak-256.
    return "0x" + hashlib.sha256(str(public_key).encode()).hexdigest()[:20]


def sign(message, private_key):
    n, d = private_key
    digest = int(hashlib.sha256(message.encode()).hexdigest(), 16) % n
    return pow(digest, d, n)


def verify(message, signature, public_key):
    n, e = public_key
    digest = int(hashlib.sha256(message.encode()).hexdigest(), 16) % n
    return pow(signature, e, n) == digest


public, private = keypair("correct horse battery staple")
print("address:", address(public))
tx = "pay 5 coins from bob to alice"
signature = sign(tx, private)
print("signature:", signature)
print("valid:", verify(tx, signature, public))
print("tampered amount:", verify("pay 9 coins from bob to alice", signature, public))
print("tampered signature:", verify(tx, signature + 1, public))
other_public, _ = keypair("a different seed")
print("other address:", address(other_public))
print("same address:", address(other_public) == address(public))""",
        "line_notes": [
            "The seed is hashed once to choose the toy primes: the same seed gives the same keypair and address.",
            "e is chosen coprime to phi, and d is its modular inverse - the two exponents undo each other.",
            "The address is a hash of the public key, not a copy: you cannot recover the key from it.",
            "sign hashes the message first, so a long message still fits inside n.",
            "verify uses only the public key - that is what makes it a signature and not a password.",
            "A tampered message or signature fails, which is the whole security property in one line.",
            "This is textbook RSA without padding: real schemes use ECDSA or Schnorr with domain-separated hashes.",
        ],
        "expected_output": """address: 0x8c6dba7d55a2f14aacf6
signature: 166831
valid: True
tampered amount: False
tampered signature: False
other address: 0x7957ca1947c38187cb00
same address: False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports 'my tokens vanished but I never sent them'. The transfer is not the "
            "problem: an earlier approve named a contract as spender with an unlimited allowance, "
            "and the contract pulled the tokens. Diagnose by listing the token's Approval events "
            "and the current allowance for each spender, then revoke by sending approve(spender, "
            "0) and confirming the allowance is zero. Preventive fixes: treat every approval like "
            "a transfer, prefer a limited allowance over unlimited, use a wallet that shows the "
            "spender and amount, and review approvals periodically. Do not delete the approval "
            "from the UI and assume it is gone - only the on-chain transaction changes state."
        ),
        "followups": [
            {
                "q": "Can I recover a wallet from its address?",
                "a": "No. The address is derived from the public key, which is derived from the private key, and the derivation is one-way. Only the seed phrase or private key restores control.",
            },
            {
                "q": "What exactly is a seed phrase?",
                "a": "A human-readable encoding of the entropy used to derive all keys in a wallet, often 12 or 24 words. Anyone with the words controls the wallet, so it must never be typed into a website or shared.",
            },
            {
                "q": "Why does a signature not leak the private key?",
                "a": "The maths is designed so that producing a valid signature without the key is infeasible, even after seeing many valid signatures. In ECDSA the one-time nonce matters too: reusing it leaks the key.",
            },
            {
                "q": "What is the difference between signing and approving?",
                "a": "Signing authorises one transaction or message. An approval is a transaction that grants a persistent allowance to a spender, who can then move funds later without your signature.",
            },
            {
                "q": "What happens if I lose my key?",
                "a": "You lose control of the funds at that address; no support line can reset it. That is why the seed backup and its safe storage are part of the design, not an afterthought.",
            },
        ],
        "spoken_answer": (
            "A wallet manages keys; the chain holds balances. Entropy becomes a seed phrase, the "
            "seed derives private keys, the private key derives a public key, and the address is "
            "a one-way hash of the public key. To send, I sign a hash of the transaction with the "
            "private key; nodes verify it with the public key and then check balance and nonce. "
            "The seed phrase is the master backup - anyone who sees it controls the funds - and "
            "an address can never be reversed into keys. Approvals are separate: approve grants "
            "a spender an allowance, so an unlimited approval is a standing risk that must be "
            "revoked on-chain. In the demo I show sign, verify, tamper detection and two seeds "
            "giving different addresses, with toy RSA rather than real ECDSA."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/mentor_code_cs.py, the bc-wallets-keys lesson starts with 'Toy textbook RSA. Real wallets use secp256k1 ECDSA.' Why is that comment not optional?",
                "a": "The code is deliberately simple arithmetic, and without the caveat a learner could believe it is wallet-grade. The comment marks exactly which part is the interface (sign/verify) and which part is a stand-in (the curve and padding).",
            },
            {
                "q": "The same lesson derives the address as sha256(str(public_key))[:20]. Bitcoin and Ethereum derive addresses differently. What is the teachable part?",
                "a": "The one-way derivation from the public key, not the exact encoding: Bitcoin uses SHA-256 then RIPEMD-160 (then Base58Check) and Ethereum the last 20 bytes of Keccak-256. The demo truncates SHA-256 as a stand-in and says so.",
            },
            {
                "q": "app/coach/content/extended.py lists 'The wallet stores the coins' as a misconception for this topic. Why is that the first one to correct?",
                "a": "Because it leads to every other misunderstanding: if the wallet held the coins, losing the wallet would mean losing the coins and backing up the app would be enough. Once the keys are the wallet and the chain is the ledger, custody and approvals make sense.",
            },
        ],
        "exercise": (
            "Run the code. Change the transaction text by one character and predict which line "
            "changes. Then sign with a different seed and verify against the original address - "
            "explain why it fails."
        ),
        "common_errors": [
            "Believing the wallet stores the coins",
            "Typing a seed phrase into any site or chat",
            "Treating an approval as harmless",
            "Assuming an address can be reversed into keys",
            "Using textbook crypto for real funds",
        ],
        "modifications": [
            "Print the allowance before and after a simulated revoke.",
            "Sign two different messages and show that the signatures differ.",
            "Show the full address hash and explain what a checksum adds.",
        ],
        "challenge": (
            "Model a token with approve and transferFrom: show the allowance, an unlimited "
            "approval, a drain by the spender, and a revoke. Then write the one-line check that "
            "would have caught the drain before it happened."
        ),
        "interview": [
            {"q": "What is the difference between a wallet and an exchange account?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does a transaction signature work?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What is an unlimited approval and why is it risky?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    # ------------------------------------------------------------------
    # Game development
    # ------------------------------------------------------------------
    "gd-optimization": {
        "depth": "full",
        "intro": (
            "In one sentence: at 60 FPS you have 16.67 ms per frame, and the job is to protect "
            "the worst frame - profile, pool hot objects, avoid per-frame allocations, batch "
            "draws - not to polish the average. This lesson makes the numbers concrete."
        ),
        "what": (
            "Frame budget is the time available per frame (1000/fps ms). Optimisation is finding "
            "which subsystem consumes that budget and reducing the cost that causes spikes - CPU "
            "simulation, garbage collection, draw calls or physics - while keeping behaviour "
            "identical."
        ),
        "why": (
            "A game feels broken when one frame misses the deadline, even if the average FPS is "
            "high. Allocations trigger GC spikes, thousands of individual draws stall the GPU, "
            "and unpooled objects churn memory. Optimising the worst frame is what makes the game "
            "smooth."
        ),
        "where": [
            "A particle system with pooling",
            "GC spikes during gameplay",
            "Bullet and enemy spawn/despawn",
            "Sprite batching in the renderer",
            "Collision broad-phase with spatial structures",
        ],
        "how": [
            "Measure first: log per-frame times and read the distribution (p50, p95, p99, max), not just the average.",
            "Attribute the spike: CPU simulation, GC, draw calls, physics or I/O.",
            "Pool objects that are created and destroyed often; pre-warm to the peak live count.",
            "Reset an object's state on acquire or release - a recycled bullet must not keep its old velocity.",
            "Remove per-frame allocations: reuse lists, avoid building strings, cache objects.",
            "Batch draws by material or texture instead of one draw per sprite.",
            "Use spatial structures for neighbour queries instead of comparing every pair.",
            "Re-measure with the same workload; keep the change only if the p99 improved.",
        ],
        "tradeoffs": [
            "Pooling vs simplicity: a pool removes GC pressure but adds state-reset bugs and holds memory for the peak forever.",
            "Pre-warm vs lazy growth: a big pre-warmed pool avoids a first-play hitch but wastes memory; lazy growth is simpler but allocates at the worst moment.",
            "Batching vs flexibility: fewer draw calls mean less per-object state, but changing a material forces a new batch.",
            "Optimise vs ship: profile before optimising, and stop when the worst frame fits the budget.",
            "Spatial structure vs brute force: fewer checks but more memory and an update cost when objects move.",
            "Average vs p99: optimising the average can hide the spike that players actually feel.",
        ],
        "architecture": [
            "frame loop: input -> simulation -> physics -> render -> present, with a per-frame time budget",
            "hot path: spawn -> acquire from pool -> update -> release to pool",
            "renderer: sprites grouped by material -> draw batches",
            "profiler: per-frame timings -> percentiles -> attribution",
            "spatial index: cells or tree -> candidate pairs -> narrow phase",
        ],
        "worked_example": (
            "The demo's ten frames average 10.30 ms, which looks safely inside the 16.67 ms "
            "budget, but one frame takes 42 ms - the average hides the hitch. The pooled run "
            "allocates 6 objects instead of 18 because the pool is pre-warmed and reused, so the "
            "garbage collector sees far less churn. And 15 sprites using 2 materials become 2 "
            "draw calls instead of 15. None of this needed a profiler library: the workload is "
            "deterministic, so the counts are exact."
        ),
        "skeleton": """BUDGET_MS = 1000 / 60

frame_ms = [6, 7, 6, 8, 7, 42, 6, 7, 6, 8]

# TODO: average vs worst vs count over budget


class Pool:
    ...


# TODO: simulate with and without a pool and compare allocations

# TODO: count draw calls after batching
""",
        "implementation": """BUDGET_MS = 1000 / 60  # 16.67 ms at 60 FPS

frame_ms = [6, 7, 6, 8, 7, 42, 6, 7, 6, 8]
average = sum(frame_ms) / len(frame_ms)
worst = max(frame_ms)
over = sum(1 for ms in frame_ms if ms > BUDGET_MS)
print(f"budget: {BUDGET_MS:.2f} ms | average: {average:.2f} ms | worst: {worst} ms")
print(f"frames over budget: {over} of {len(frame_ms)}")


class Pool:
    def __init__(self, factory, size):
        self.factory = factory
        self.free = [factory(i) for i in range(size)]
        self.active = []
        self.created = size

    def acquire(self):
        if self.free:
            obj = self.free.pop()
        else:
            obj = self.factory(self.created)
            self.created += 1
        self.active.append(obj)
        return obj

    def release(self, obj):
        self.active.remove(obj)
        self.free.append(obj)


def run(use_pool, frames=6, spawn=3, lifetime=2):
    pool = Pool(lambda i: {"id": i}, 4) if use_pool else None
    live, allocated = [], 0
    for frame in range(frames):
        while live and frame - live[0][0] >= lifetime:
            _, obj = live.pop(0)
            if pool:
                pool.release(obj)
        for _ in range(spawn):
            if pool:
                live.append((frame, pool.acquire()))
            else:
                live.append((frame, {"id": allocated}))
                allocated += 1
    return pool.created if pool else allocated


print("allocations without a pool:", run(False))
print("allocations with a pool:", run(True))

sprites = ["enemy"] * 5 + ["bullet"] * 7 + ["enemy"] * 3
print(f"draw calls: {len(sprites)} sprites -> {len(set(sprites))} batches")""",
        "line_notes": [
            "BUDGET_MS is derived from the target FPS, so a 30 FPS target changes one constant.",
            "The average and the worst frame are printed together precisely because they disagree.",
            "Pool.acquire reuses a free object or grows; created counts how many ever existed.",
            "release returns the object to free - it does not reset it, so the caller must.",
            "run(False) and run(True) use the same spawn and lifetime, so the allocation counts are comparable.",
            "set(sprites) is the batching model: one draw call per distinct material.",
        ],
        "expected_output": """budget: 16.67 ms | average: 10.30 ms | worst: 42 ms
frames over budget: 1 of 10
allocations without a pool: 18
allocations with a pool: 6
draw calls: 15 sprites -> 2 batches""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "The game stutters every few seconds while the FPS counter reads a healthy 58. "
            "Diagnose with frame-time percentiles, not the average: the p99 is far above the "
            "budget and the spike coincides with a wave of enemies spawning. Attribution shows "
            "allocation inside the spawn loop, then a GC pause. Fix in order: pool the enemies "
            "and bullets, pre-warm to the peak live count, reset state on acquire, and re-measure "
            "the p99 with the same wave. A second common cause is a draw-call burst when a new "
            "sprite sheet is used - check batches per frame before blaming the CPU."
        ),
        "followups": [
            {
                "q": "Why is average FPS misleading?",
                "a": "It hides the tail. A run of 60 FPS with one 200 ms frame still stutters. Track p99 and max frame time; jank lives in the tail.",
            },
            {
                "q": "What should I pool?",
                "a": "Objects with high churn and simple state: bullets, particles, enemies, audio sources, UI rows. Do not pool rare or large objects where reuse buys nothing.",
            },
            {
                "q": "How do I choose the pool size?",
                "a": "Measure the peak live count for the scene, add a margin, and pre-warm it. Log when acquire has to grow so you notice a scene that outgrew the pool.",
            },
            {
                "q": "What is the classic pooling bug?",
                "a": "Stale state: a reused object keeps its old velocity, health or event listeners. Reset on acquire (or release), and clear references so nothing else keeps the object alive.",
            },
            {
                "q": "When is batching not worth it?",
                "a": "When sprites have many different materials or need individual state changes: you lose flexibility and gain complexity for little. Batch the big groups first.",
            },
        ],
        "spoken_answer": (
            "At 60 FPS the budget is 16.67 ms per frame, so I optimise the worst frame, not the "
            "average. First I measure: per-frame times with p50, p99 and max, then I attribute "
            "the spike to simulation, GC, draw calls or physics. The usual fixes are pooling "
            "high-churn objects and pre-warming the pool to the peak live count, removing "
            "per-frame allocations, batching draws by material, and using a spatial structure for "
            "neighbour checks. Pooling has its own bug - stale state on reuse - so I reset on "
            "acquire and write a test for it. Finally I re-measure with the same workload and "
            "keep the change only if p99 improved. In the demo, the average is 10.3 ms but one "
            "frame is 42 ms; pooling cuts 18 allocations to 6 and batching cuts 15 draws to 2."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/mentor_code_ui.py, the gd-optimization Pool's release only moves the object back to free. What must a caller do before reusing it?",
                "a": "Reset it. A recycled bullet keeps its old position, velocity and alive flag unless the caller clears them - the classic pooling bug. A production pool resets on acquire or release so callers cannot forget.",
            },
            {
                "q": "The same Pool.acquire returns None when empty and there is no factory growth. What does that force the game code to handle?",
                "a": "A None check on every spawn: either grow the pool or handle 'no bullet available' by skipping or reusing the oldest. Silent None arithmetic would crash later, far from the cause.",
            },
            {
                "q": "Pool.release uses active.remove(obj), which scans the active list. Why is that a hidden cost in a hot path?",
                "a": "It is O(n) per release, so a thousand bullets make every despawn scan a thousand entries. Swap-with-last plus an index, or a free-list of slots, keeps it O(1).",
            },
            {
                "q": "Why does the lesson print the average frame time and the worst frame together?",
                "a": "Because the point is that they disagree: the average can look fine while one frame misses the deadline. A single number would hide the bug the lesson is about.",
            },
        ],
        "exercise": (
            "Run the code. Change the frame list so the average is under budget but two frames "
            "exceed it, and explain why an average-based test would pass. Then shrink the pool "
            "size to 2 and watch the allocation count."
        ),
        "common_errors": [
            "Optimising before profiling",
            "Judging smoothness by average FPS",
            "Forgetting to reset pooled objects",
            "Pooling everything, including rare objects",
            "One draw call per sprite",
        ],
        "modifications": [
            "Add a reset step to Pool.acquire and show what it changes.",
            "Make BUDGET_MS depend on a target FPS argument and compare 30 vs 60.",
            "Add a 'released' counter and prove that the steady state reuses instead of allocating.",
        ],
        "challenge": (
            "Take a small game loop with spawn and despawn, measure allocations with and without "
            "a pool, add a deliberately missing reset and write the test that catches it. Report "
            "p50, p99 and max before and after."
        ),
        "interview": [
            {"q": "You have 16 ms per frame. How do you decide what to optimise?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is object pooling and when is it a mistake?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you find a stutter that the FPS counter does not show?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
