"""Deep-topic blueprints, batch CS: verbal cloze plus five HR answers.

Six full-depth entries for topics that had none: one verbal topic (fill in
the blanks) and five behavioural topics (strengths, why this company,
employment gaps, leadership, and questions to ask). Each entry follows the
hand-written format: the mechanism, real trade-offs, a runnable example
with its exact output, a debugging case, five answered follow-ups, a spoken
answer and a project drill grounded in this repository.

Nothing here imports the application at import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "verbal-fill-blanks": {
        "depth": "full",
        "intro": (
            "In one sentence: a fill-in-the-blank is a three-filter choice - meaning from the "
            "sentence's logic, grammar from the blank's position, and collocation from the words "
            "around it. This lesson shows the filters, a small scorer, the traps the repo's own "
            "questions contain, and the follow-ups an interviewer will ask."
        ),
        "what": (
            "A cloze item hides one word and offers options. The sentence supplies the "
            "constraints: a contrast connector flips the expected meaning, a cause connector "
            "predicts a consequence, the blank's position fixes the part of speech and tense, "
            "and the surrounding words restrict which synonym fits. Solving it is not 'know the "
            "biggest word'; it is predicting first and then eliminating."
        ),
        "why": (
            "Because the same skill appears in documentation, code review and exams: read the "
            "whole context, infer what must be true, then choose the smallest option that "
            "satisfies every constraint. Option-first readers anchor on a familiar word and "
            "rationalise it afterwards; prediction-first readers notice when an option "
            "contradicts the sentence. The repo's verbal questions deliberately mix degree, "
            "tense and meaning, so the habit has to be general."
        ),
        "where": [
            "Placement and aptitude tests",
            "Editing documentation and release notes",
            "Reading error messages where one word changes the meaning",
            "Email and report writing",
            "Interview whiteboard explanations",
        ],
        "how": [
            "Read the full sentence, including the clause after the blank.",
            "Name the clue: contrast (but, although, however), cause (because, since, therefore), degree (so ... that, too ... to) or restatement.",
            "Predict a word in your own words before looking at the options.",
            "Fix the part of speech and tense from the blank's position.",
            "Eliminate every option that breaks grammar.",
            "Among the survivors, compare meaning with your predicted sense.",
            "Use collocation for near-synonyms: which word naturally pairs with its neighbours?",
            "Plug the choice back in and reread; if it needs a second read to sound right, it is wrong.",
        ],
        "tradeoffs": [
            "Predict first vs scan options: predicting protects you from traps but takes a few seconds; scanning feels faster and is easier to bias.",
            "Grammar vs meaning: an option can be the right part of speech and still be semantically impossible ('convinced results').",
            "Collocation vs creativity: natural pairs ('heavily criticised') are strong evidence, but idioms can mislead a literal reading.",
            "Local clue vs global clue: the blank's neighbours suggest one word, the second clause may rule it out - always read to the end.",
            "Elimination vs overthinking: with four options, two are usually clearly wrong; time spent splitting the last two is where rereading pays.",
            "Speed vs accuracy in exams: a time cap per item stops one hard blank from eating the section.",
        ],
        "architecture": [
            "sentence -> clue type (contrast / cause / degree / restatement)",
            "clue -> predicted meaning + part of speech + tense",
            "options -> grammar filter -> meaning filter -> collocation ranking",
            "chosen word -> plug back into the full sentence -> reread check",
            "review -> why each distractor is wrong (polarity, form, collocation, subject)",
        ],
        "worked_example": (
            "Take verbal-fb-1: 'The results were ___; we could not draw a conclusion.' The "
            "second clause says a conclusion was impossible, so the blank must mean 'not "
            "conclusive'. 'Conclusive' and 'decisive' say the opposite; 'convinced' is an "
            "adjective but describes a person, not results; 'inconclusive' is the only option "
            "that is both the right form and the right sense - and it collocates with "
            "'results'. Now verbal-fb-4: 'The report was ___ criticised for its unsupported "
            "claims.' 'For its unsupported claims' asserts that the criticism happened, so the "
            "adverb must intensify. 'Heavily' means strongly; 'hardly', 'barely' and 'scarcely' "
            "mean almost not at all and reverse the sentence. Same grammar, opposite meaning: "
            "that is the degree clue."
        ),
        "skeleton": """CASES = [
    ("The results were ___; we could not draw a conclusion.",
     "adj", "negative", {"positive"},
     [("conclusive", "adj", "positive"),
      ("inconclusive", "adj", "negative"),
      ("decisive", "adj", "positive"),
      ("convinced", "adj", "person")]),
]
COLLOCATIONS = {("inconclusive", "results")}


def score(sentence, word, pos, sense, case):
    # TODO: grammar (+2), meaning (+3), rejected sense (-3), collocation (+2)
    ...

# TODO: rank the options for every case and print the pick with its reasons
""",
        "implementation": """CASES = [
    ("The results were ___; we could not draw a conclusion.",
     "adj", "negative", {"positive"},
     [("conclusive", "adj", "positive"),
      ("inconclusive", "adj", "negative"),
      ("decisive", "adj", "positive"),
      ("convinced", "adj", "person")]),
    ("Although the task was difficult, she ___ it on time.",
     "verb-past", "complete", set(),
     [("completed", "verb-past", "complete"),
      ("completes", "verb-present", "complete"),
      ("completing", "verb-ing", "complete"),
      ("has complete", "verb-broken", "complete")]),
    ("We need to ___ the decision until the data arrives.",
     "verb-base", "postpone", {"be-unlike"},
     [("defer", "verb-base", "postpone"),
      ("differ", "verb-base", "be-unlike"),
      ("define", "verb-base", "specify"),
      ("demand", "verb-base", "request")]),
    ("The report was ___ criticised for its unsupported claims.",
     "adverb", "strong", {"weak"},
     [("hardly", "adverb", "weak"),
      ("heavily", "adverb", "strong"),
      ("barely", "adverb", "weak"),
      ("scarcely", "adverb", "weak")]),
    ("Her explanation was so ___ that everyone understood it.",
     "adj", "clear", {"unclear", "boring"},
     [("ambiguous", "adj", "unclear"),
      ("lucid", "adj", "clear"),
      ("obscure", "adj", "unclear"),
      ("tedious", "adj", "boring")]),
]

COLLOCATIONS = {
    ("inconclusive", "results"),
    ("completed", "task"),
    ("defer", "decision"),
    ("heavily", "criticised"),
    ("lucid", "explanation"),
}


def score(sentence, word, pos, sense, case):
    expected_pos, expected_sense, rejected, _options = case[1:]
    total = 0
    notes = []
    if pos == expected_pos:
        total += 2
        notes.append("grammar+2")
    if sense == expected_sense:
        total += 3
        notes.append("meaning+3")
    if sense in rejected:
        total -= 3
        notes.append("wrong-sense-3")
    for first, second in COLLOCATIONS:
        if first == word and second in sentence.lower():
            total += 2
            notes.append("collocation+2")
            break
    return total, notes


for number, case in enumerate(CASES, 1):
    ranked = []
    for option in case[4]:
        total, notes = score(case[0], *option, case)
        ranked.append((total, option[0], notes))
    ranked.sort(key=lambda row: (-row[0], row[1]))
    top = ranked[0]
    scores = ", ".join(f"{word} {total}" for total, word, _notes in ranked)
    print(f"{number}. {case[0]}")
    print(f"   scores: {scores}")
    print(f"   pick {top[1]} ({top[0]}): {', '.join(top[2])}")""",
        "line_notes": [
            "Each option is (word, part of speech, sense): the three things a solver checks.",
            "The case's pos and sense are the human prediction step; the code ranks options against it, it does not read English.",
            "A rejected sense costs 3, exactly the meaning reward: an antonym cannot win on grammar alone.",
            "Collocation only counts when the partner word is really in the sentence, so it cannot rescue an unrelated option.",
            "Sorting by (-score, word) makes ties deterministic and alphabetical.",
            "Printing every score, not just the winner, shows the margin; a one-point margin is a warning that the item is ambiguous.",
        ],
        "expected_output": """1. The results were ___; we could not draw a conclusion.
   scores: inconclusive 7, convinced 2, conclusive -1, decisive -1
   pick inconclusive (7): grammar+2, meaning+3, collocation+2
2. Although the task was difficult, she ___ it on time.
   scores: completed 7, completes 3, completing 3, has complete 3
   pick completed (7): grammar+2, meaning+3, collocation+2
3. We need to ___ the decision until the data arrives.
   scores: defer 7, define 2, demand 2, differ -1
   pick defer (7): grammar+2, meaning+3, collocation+2
4. The report was ___ criticised for its unsupported claims.
   scores: heavily 7, barely -1, hardly -1, scarcely -1
   pick heavily (7): grammar+2, meaning+3, collocation+2
5. Her explanation was so ___ that everyone understood it.
   scores: lucid 7, ambiguous -1, obscure -1, tedious -1
   pick lucid (7): grammar+2, meaning+3, collocation+2""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Suppose the scorer picks 'hardly' for 'The report was ___ criticised for its "
            "unsupported claims.' The grammar filter passes (adverb), and if the sense label "
            "were 'negative' the meaning filter would pass too - but the second clause says the "
            "criticism happened, so 'hardly criticised' (almost not criticised) contradicts it. "
            "Diagnose by plugging the winner back in and paraphrasing the whole sentence, then "
            "print the scores to see whether grammar, meaning or collocation produced the pick. "
            "Fix the sense label, not the option list: the clue is in the second clause, not in "
            "the word's polarity in isolation. Re-run all five cases afterwards, because a "
            "changed label can flip another item."
        ),
        "followups": [
            {
                "q": "Why is 'convinced' wrong in 'The results were ___'?",
                "a": "'Convinced' is an adjective, so it passes the grammar filter, but it describes a person's state of mind, not a property of results. A person can be convinced; results are conclusive or inconclusive. This is why part-of-speech matching is necessary but not sufficient - the option must also agree with the subject. The repo's distractor set is built exactly around that gap: one option is grammatically fine and semantically wrong.",
            },
            {
                "q": "How does a contrast connector change your prediction?",
                "a": "It tells you the second clause departs from the first, so predict the opposite polarity or the surprising outcome. In 'Although the task was difficult, she completed it', the contrast is difficulty versus completion: the blank is the positive outcome, not another difficulty word. Without the connector you might predict 'struggled'; with it you predict 'finished anyway'. The connector is a free hint - use it before the options.",
            },
            {
                "q": "What is collocation, and when does it decide between two options?",
                "a": "Collocation is the habitual company words keep: 'heavily criticised', 'good at', 'depend on', 'inconclusive results'. When two options are near-synonyms and both fit the grammar and the meaning, collocation is the tie-breaker - one of them sounds native with these neighbours and the other does not. It is evidence, not proof: a strong collocation can still be wrong if the sentence's logic rejects it, so it ranks after meaning, never before.",
            },
            {
                "q": "Why is the longest or most technical option often a trap?",
                "a": "Because length and jargon feel like authority, and test writers know it. The repo's misconceptions list both 'The longest option is the answer' and 'Any synonym fits the blank' precisely because they are the two most common wrong heuristics. A long option can be the right one, but only because it fits meaning, grammar and collocation - never because of its size. If you notice yourself choosing it for its sound, re-run the three filters.",
            },
            {
                "q": "How would you check a cloze item for ambiguity?",
                "a": "Plug every option back in and ask whether more than one produces a grammatical, sensible sentence. If two survive, the item is ambiguous and needs a stronger clue - a sharper connector, a tighter collocation, or a second clause that rules one out. Then check the answer key against the explanation: the explanation should name the clue that eliminates each distractor, not just restate the answer. The scorer in this lesson makes the check visible by printing the margin.",
            },
        ],
        "spoken_answer": (
            "I treat a fill-in-the-blank as three filters. First I read the whole sentence and "
            "predict a word before looking at the options, because the options are designed to "
            "be tempting. Then I check the part of speech and tense from the blank's position, "
            "and finally I compare the survivors by meaning and collocation - 'heavily "
            "criticised', not 'hardly criticised', because the sentence says the criticism "
            "happened. I always plug the choice back and reread. In the repo's five authored "
            "questions the pattern repeats: one option is the right form but the wrong sense, "
            "or the right sense but the wrong form. The scorer in this lesson shows the margin, "
            "and a small margin means the item is ambiguous rather than that I am done."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/verbal.py, verbal-fill-blanks, says 'predict a word in your own words, then pick the closest option.' Why predict before looking at the options?",
                "a": "Because the options are written to be tempting: two often share the blank's part of speech and one is a familiar word. Predicting first gives you an independent target, so you choose by fit instead of by recognition. The topic's shortcut says the same - cover the options, read, predict. The five authored questions show it: in verbal-fb-1 the second clause ('we could not draw a conclusion') predicts a negative adjective before you ever see 'inconclusive'.",
            },
            {
                "q": "verbal-fb-4 is 'The report was ___ criticised for its unsupported claims.' with options hardly, heavily, barely, scarcely. Why is heavily right and the other three wrong?",
                "a": "The clause 'for its unsupported claims' asserts that criticism happened. Hardly, barely and scarcely all mean 'almost not', so they reverse the sentence; heavily means strongly and matches the asserted criticism. The question's own explanation says it: 'Heavily means strongly; the others reverse or weaken the meaning.' This is a degree clue, not a synonym clue - the three distractors are near-synonyms of each other, not of the answer.",
            },
            {
                "q": "verbal-fb-2 is 'Although the task was difficult, she ___ it on time.' Which filters point to 'completed'?",
                "a": "Tense and collocation. 'On time' and the completed past event need the past form 'completed'; 'completes' is present, 'completing' needs an auxiliary, and 'has complete' is ungrammatical. 'Completed the task' is also the natural collocation. The 'although' tells you the second clause is the positive outcome that contrasts with the difficulty, so the meaning is 'finished', not 'started' or 'failed'.",
            },
            {
                "q": "app/coach/evaluation.py's _stem strips suffixes like 'ing' and 'ed' before _phrase_present compares words. Why is that leniency risky for a fill-in-the-blank?",
                "a": "Because _stem deliberately treats 'grounding' and 'grounded' as the same idea, which is right when judging meaning but wrong when the blank is testing form. 'She has completed' and 'She completed' mean almost the same, but only one fits a past-tense slot. The judge can be lenient; the cloze solver must check part of speech and tense separately - exactly the second filter this lesson's scorer applies.",
            },
            {
                "q": "app/coach/evaluation.py's GRAMMAR_RULES has a rule for 'more better'. What kind of error is that?",
                "a": "A double comparative: 'better' is already the comparative of 'good', so adding 'more' is redundant. It is a form error, not a meaning error - the sentence is understandable. That is why a fill-in-the-blank needs a grammar filter after the meaning filter: an option can be semantically perfect and still be the wrong form.",
            },
        ],
        "exercise": (
            "Run the scorer unchanged. Then change case 4's expected sense from 'strong' to "
            "'weak' and explain why every score flips - and why the sentence's second clause "
            "says the original label was right. Finally add a sixth case of your own and make "
            "the scorer's top-two margin at least 3."
        ),
        "common_errors": [
            "Reading the options before the sentence.",
            "Ignoring the connector: 'although' before a positive clause.",
            "Matching meaning but not part of speech or tense.",
            "Treating near-synonyms as interchangeable when only one collocates.",
            "Choosing the longest or most technical option.",
            "Not plugging the answer back into the full sentence.",
        ],
        "modifications": [
            "Print the full ranked list and flag any case whose top-two margin is under 3.",
            "Replace the hand-written sense labels with a small polarity dictionary and see which cases become ambiguous.",
            "Add a tense-only case where all options share the same meaning.",
        ],
        "challenge": (
            "Take the five authored questions in app/coach/content/verbal.py, write a one-line "
            "rationale for every distractor, and have a peer solve the items without the "
            "options. If their prediction is not close to the key, the item's clue is too weak - "
            "rewrite the sentence, not the explanation."
        ),
        "interview": [
            {"q": "How do you solve a fill-in-the-blank under time pressure?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "What is collocation, and why does it matter?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Why can the longest option be wrong?", "company": "Wipro", "evidence": "COMMON PATTERN"},
        ],
    },
    "hr-strength": {
        "depth": "full",
        "intro": (
            "In one sentence: a strength is a claim plus evidence, a weakness is a real gap plus "
            "a plan and progress, and both must survive one follow-up. This lesson turns that "
            "into a checklist you can run, with the exact traps the repo's own HR content warns "
            "about."
        ),
        "what": (
            "Two questions that are really one: can you describe yourself with evidence and "
            "without cliches? A strength answer names one capability the role needs and proves "
            "it with a project example - situation, decision, outcome. A weakness answer names a "
            "real, non-disqualifying gap, its cost, the specific action you took and the "
            "evidence that it is better. 'Why should we hire you as a fresher' is the two aimed "
            "at the job: relevant proof, working style, honest gap plus plan."
        ),
        "why": (
            "Because a fresher cannot win on years, so credibility has to come from "
            "specificity. Adjectives are free; an example with a decision and an outcome is not. "
            "The weakness question is a trust test - a fake weakness costs more than an honest "
            "one - and the improvement plan is the actual thing being hired: coachability. "
            "Interviewers are not scoring your self-description, they are checking whether your "
            "claims survive the next question."
        ),
        "where": [
            "The HR round of campus and fresher hiring",
            "The final manager round",
            "Internship-to-full-time conversion",
            "Answering 'why should we hire a fresher?'",
            "Performance reviews, where the same evidence habit applies",
        ],
        "how": [
            "Start from the role: which strength does this job actually need?",
            "Pick one story with a decision and a result - not a list.",
            "Say the claim in one line, then the story, then the takeaway.",
            "For a weakness, choose something real and off the critical path.",
            "State its cost without drama.",
            "Describe the specific change, not 'I will try harder'.",
            "Show progress with a before/after or a number.",
            "For why-hire: proof, style, honest gap, role fit.",
            "Cut fillers, absolutes and cliches; keep it to 60-90 seconds.",
        ],
        "tradeoffs": [
            "Honesty vs impression: hiding the gap may win the round and cost trust on the job; naming it with a plan is stronger.",
            "Depth vs breadth: five shallow strengths are forgettable; one example you can defend is memorable.",
            "Real vs disqualifying weakness: choose something off the critical path, not the skill the role depends on.",
            "Polish vs authenticity: a rehearsed answer sounds fake; markers are prompts, not a script.",
            "Fresher status: you cannot win on experience, so you compete on artefacts, pace and coachability - and must say so plainly.",
            "Improvement plan vs oversharing: the plan is about work, not therapy; keep the private detail out.",
        ],
        "architecture": [
            "question -> what counts as evidence -> one story -> one-line takeaway",
            "strength: claim -> example -> decision -> outcome",
            "weakness: real gap -> cost -> action -> measured progress",
            "why hire: role need -> proof -> honest gap -> plan",
            "style layer: STAR shape and short sentences; substance layer: is the evidence real",
            "checker: marker hits are prompts, not proof",
        ],
        "worked_example": (
            "Run the lesson and read it as a checklist. 'I am a hard worker' gets 'revise: add "
            "example, outcome' because it is a claim with no evidence. The debugging answer "
            "passes: it names the situation (retrieval returned wrong chunks), the decision "
            "(log the ids, fix the filter) and the outcome (fixed). 'I am a perfectionist' is "
            "rejected as a humble-brag before the plan is even considered - order matters, "
            "because 'so I now delegate' would otherwise pass the plan check. The estimate "
            "weakness passes with plan and progress; 'public speaking is hard' fails both. "
            "Every verdict is a prompt for a rewrite, not a score of the person."
        ),
        "skeleton": """CHECKS = {
    "example": ("for example", "when ", "because", "i built", "i debugged"),
    "outcome": ("result", "reduced", "shipped", "fixed"),
    "plan": ("i now", "next i", "i practice"),
    "progress": ("improved", "since ", "on time"),
}
CLICHES = ("perfectionist", "work too hard", "no weaknesses")

# TODO: cases for two strengths and three weaknesses
# TODO: review(kind, answer) -> hits, cliche, verdict
# TODO: print one row per answer and a summary
""",
        "implementation": """CHECKS = {
    "example": ("for example", "when ", "because", "i built", "i debugged", "in my project"),
    "outcome": ("result", "reduced", "improved", "shipped", "saved", "fixed", "so the"),
    "plan": ("i now", "so i", "next i", "i practice", "i am learning", "each "),
    "progress": ("improved", "from ", "since ", "last ", "shipped", "on time"),
}
CLICHES = ("perfectionist", "work too hard", "no weaknesses", "too dedicated", "always give 100")
CASES = [
    ("strength", "I am a hard worker."),
    ("strength", "I debug systematically: when retrieval returned the wrong chunks, I logged the chunk ids and fixed the filter."),
    ("weakness", "I am a perfectionist."),
    ("weakness", "I used to rush estimates. I now split work into small steps, and my last two projects shipped on time."),
    ("weakness", "Public speaking is hard for me."),
]
NEEDS = {"strength": ("example", "outcome"), "weakness": ("plan", "progress")}


def review(kind, answer):
    text = answer.lower()
    hits = {name: any(marker in text for marker in markers) for name, markers in CHECKS.items()}
    cliche = any(phrase in text for phrase in CLICHES)
    missing = [name for name in NEEDS[kind] if not hits[name]]
    if kind == "weakness" and cliche:
        verdict = "humble-brag"
    elif missing:
        verdict = "revise: add " + ", ".join(missing)
    else:
        verdict = "pass"
    return hits, cliche, verdict


def flag(value):
    return "Y" if value else "N"


passed = 0
for kind, answer in CASES:
    hits, cliche, verdict = review(kind, answer)
    passed += verdict == "pass"
    row = " ".join(f"{name}={flag(hits[name])}" for name in CHECKS)
    print(f"{kind:8s} {row} cliche={flag(cliche)} -> {verdict}")
    print(f"         {answer}")
print(f"summary: {passed}/{len(CASES)} pass")""",
        "line_notes": [
            "The marker tuples are prompts, not judgement: a good answer can miss a marker and a bad one can game it.",
            "Lowercasing once makes every check case-insensitive without repeating .lower().",
            "The cliche check is a veto for weaknesses and runs before the plan check, because a cliche often arrives with a plan attached.",
            "Strength and weakness require different fields: evidence/outcome vs plan/progress.",
            "The answer is printed under each row so a human can disagree with the checker.",
            "The summary counts only 'pass', so 'humble-brag' is visibly not a pass.",
        ],
        "expected_output": """strength example=N outcome=N plan=N progress=N cliche=N -> revise: add example, outcome
         I am a hard worker.
strength example=Y outcome=Y plan=N progress=N cliche=N -> pass
         I debug systematically: when retrieval returned the wrong chunks, I logged the chunk ids and fixed the filter.
weakness example=N outcome=N plan=N progress=N cliche=Y -> humble-brag
         I am a perfectionist.
weakness example=N outcome=Y plan=Y progress=Y cliche=N -> pass
         I used to rush estimates. I now split work into small steps, and my last two projects shipped on time.
weakness example=N outcome=N plan=N progress=N cliche=N -> revise: add plan, progress
         Public speaking is hard for me.
summary: 2/5 pass""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A marker anywhere in the answer satisfies the check, even when it belongs to a "
            "different claim. 'I used to rush estimates, and I fixed a bug once' passes "
            "'outcome' for the weakness even though the outcome is unrelated to the weakness. "
            "Diagnose by printing which marker matched and where it sits in the text, not just "
            "the boolean flag. Fix by checking each claim sentence by sentence - the plan must "
            "belong to the weakness sentence - and re-run all five cases, because a stricter "
            "matcher will flip some passes too. The checker is a smoke test; the human review is "
            "the real judge."
        ),
        "followups": [
            {
                "q": "What makes a weakness answer safe without being fake?",
                "a": "Choose a real gap that is not the core requirement of the role, state its cost plainly, describe the specific action you took, and give evidence that it improved. 'I used to rush estimates, so I now split work into small steps and my last two projects shipped on time' is safe because the weakness is real, the fix is concrete and the progress is checkable. A weakness that would disqualify you is not brave, it is unstrategic; one that costs nothing is not honest.",
            },
            {
                "q": "Why is 'perfectionism' a bad answer even if it is true?",
                "a": "Because it names no real cost and quietly asks for praise: the interviewer hears that you either lack self-awareness or are avoiding the question. The repo's hr-strength topic says to avoid cliches and 'perfectionism' specifically, and projects.py names the sibling cliche 'I work too hard'. If perfectionism genuinely hurts you, say what it cost - a missed deadline, over-engineering - and what you changed. Otherwise pick another weakness.",
            },
            {
                "q": "How do you choose which strength to present?",
                "a": "Start from the role's requirements, then pick the strength you can prove with a concrete story. Keep two or three prepared with different evidence - one technical, one about working with people - and choose in the room based on what the interviewer seems to care about. A fixed script ignores the role you are actually interviewing for; the same strength can be the right answer in one interview and irrelevant in another.",
            },
            {
                "q": "How do you answer 'why should we hire you as a fresher'?",
                "a": "Three specifics and one honest gap. First the proof: the projects that match the job description, described end to end. Second the working style: how you debug, document and ask for help. Third the honest part: you are a fresher, you will need onboarding, and here is how you learn fast. Close by connecting to the role's actual needs, not by claiming to be the best candidate. The repo's proj-why-hire-you question lists exactly those must-mention points, including 'honest' next to 'role fit'.",
            },
            {
                "q": "What if you have no professional example?",
                "a": "Use projects, coursework and training, and say 'fresher' plainly rather than implying otherwise. The evidence standard does not change: one example, one decision, one outcome. A debugging story from your own project is stronger than an adjective, and an honest gap plus a plan is exactly what the fresher question is testing. Do not borrow a team's result as your own - describe your part precisely.",
            },
        ],
        "spoken_answer": (
            "For strengths I pick something the role needs and prove it with one story: I debug "
            "systematically, and when retrieval returned the wrong chunks I logged the chunk ids "
            "and fixed the filter instead of guessing at the model. For weaknesses I choose "
            "something real that is not the core requirement: I used to rush estimates, so I now "
            "split work into small steps and check each one, and my last two projects shipped on "
            "time. For 'why hire you' I put the two together aimed at the job: I have shipped "
            "end-to-end projects, I work in a way a team can use, and I am a fresher who learns "
            "fast and says so. I keep every claim specific enough to survive a follow-up."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/projects.py, hr-strengths-weaknesses, says 'Strength + evidence.' What counts as evidence in an interview answer?",
                "a": "One specific example with a decision and an outcome - 'when retrieval returned irrelevant chunks, I compared chunk sizes and added metadata filtering' - not an adjective. The topic's explanation makes the same point: a strength is credible only with an example. The checker in this lesson looks for evidence markers, but a marker is not proof; the listener still judges whether the example is real.",
            },
            {
                "q": "The proj-why-hire-you question in projects.py lists must_mention ['relevant projects', 'end-to-end', 'debugging', 'learning', 'honest', 'role fit']. Why 'honest' next to 'role fit'?",
                "a": "Because a fresher cannot win on experience, so the answer must sell capability without pretending to years. The question's advanced answer says to address the risk directly - what you lack in production experience you compensate for with fundamentals and a short ramp-up - and to connect to the job description rather than claim to be the best. Honesty and role fit are the two halves of that.",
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
                "q": "The topic says to avoid cliches and names 'perfectionism' specifically. Where else in the repo is that warning repeated?",
                "a": "In app/coach/content/extended.py's hr-strength topic, which warns against cliches and perfectionism, and in projects.py's hr-strengths-weaknesses misconceptions, which names the fake weakness 'I work too hard'. The repetition is deliberate: it is the most common rehearsed answer, and both content files treat it as a trust problem rather than a style problem.",
            },
        ],
        "exercise": (
            "Run the lesson unchanged. Add a strength that passes the marker check but is still "
            "vague ('I am good at Python because I like it') and explain why the checker cannot "
            "see the difference. Then rewrite it with a decision and an outcome and compare the "
            "two rows."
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
            "Write a rubric with separate evidence and structure dimensions, score ten of your "
            "own recorded answers with it, then have a peer score the same ten blindly. Where do "
            "you disagree, and is the rubric or the peer wrong?"
        ),
        "interview": [
            {"q": "Tell me about a strength and a weakness.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why should we hire you as a fresher?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What is your biggest weakness, and what have you done about it?", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
    "hr-why-company": {
        "depth": "full",
        "intro": (
            "In one sentence: answer with one thing you actually verified about the company, "
            "connect it to the role, and say what you want to learn - never recite marketing or "
            "claim inside knowledge. This lesson shows a specificity checker, the repo's "
            "evidence policy, and the follow-ups an interviewer will ask."
        ),
        "what": (
            "A three-part answer: a verified specific (a product you used, a page you read, a "
            "line in the job description), role fit (why that matters for this job) and "
            "direction (what you want to learn). 'Why this company' is not 'why any company'; "
            "the specific is the proof you did the work, and the role link is the proof you "
            "understand the job."
        ),
        "why": (
            "Because the question is a proxy for 'will you care enough to prepare?' and for "
            "fit. Prestige is transferable to any employer and gives the interviewer nothing to "
            "probe. A verified specific invites a real conversation, and connecting it to the "
            "role shows you understand the work. It also protects you: if you join for the logo, "
            "you will be surprised by the job."
        ),
        "where": [
            "The HR round",
            "The final manager round",
            "Internship-to-full-time conversion",
            "Career fairs and networking",
            "The thank-you note after an interview",
        ],
        "how": [
            "Read the job description first; note two or three requirements.",
            "Pick a product, docs page or engineering post you actually used or read.",
            "Verify one fact on an official page and keep the URL.",
            "Connect that fact to a project of yours.",
            "Connect it to the role's day-to-day work.",
            "Say what you want to learn, concretely.",
            "Keep it to 45-60 seconds; one specific beats three.",
            "Do not claim to know their process, team or internals.",
        ],
        "tradeoffs": [
            "Specificity vs flattery: a fact you used is memorable; a compliment is forgettable.",
            "One deep fact vs three shallow: depth invites follow-ups you can handle.",
            "Enthusiasm vs evidence: tone is free, but the interviewer is checking the claim.",
            "Company vs role: a great company fact with no role link is an answer to a different question.",
            "Research time vs diminishing returns: one official source beats ten rumour threads.",
            "Confidence vs honesty: saying 'I could not verify this' is better than asserting it.",
        ],
        "architecture": [
            "research: official site / blog / docs / JD -> verified facts with source URLs",
            "self: projects and skills -> matching proof",
            "role: JD requirements -> what the job actually needs",
            "answer: verified specific -> role fit -> learning goal",
            "guardrail: REPORTED stays reported, PREDICTED stays predicted",
        ],
        "worked_example": (
            "Run the checker on three answers. The prestige answer ('market leader, great "
            "culture') is labelled generic praise and scores -2: it is transferable and gives "
            "nothing to probe. The second answer names the open-source SDK and streaming "
            "ingestion, then ties it to the role's data work: verified specific plus role fit, "
            "+5, strong. The third says 'I know your team uses Kafka for everything' - Kafka is "
            "in the brief, yet the process check runs first and labels it an unverified process "
            "claim, -3. The lesson is that a true fact wrapped in inside knowledge is still a "
            "risk."
        ),
        "skeleton": """BRIEF = ("streaming ingestion", "open-source python sdk", "kafka")
GENERIC = ("market leader", "prestige", "great culture")
PROCESS = ("your process", "your team uses", "i know your")
ROLE = ("this role", "the role", "the job")
CASES = [
    "I want to join Demo because it is a market leader with great culture.",
    "I used Demo's open-source Python SDK and read how your streaming ingestion handles late events. This role's data work is exactly what I want to learn more about.",
    "I know your team uses Kafka for everything, so I would fit right in.",
]
# TODO: classify each sentence, weight the labels, print a verdict
""",
        "implementation": """BRIEF = ("streaming ingestion", "open-source python sdk", "kafka")
GENERIC = ("market leader", "prestige", "great culture", "reputed", "best company", "world class")
PROCESS = ("your process", "your interview", "you use", "your team uses", "i know your")
ROLE = ("this role", "the role", "the position", "the job", "your team")
LEARN = ("learn", "grow", "improve", "develop")
CASES = [
    "I want to join Demo because it is a market leader with great culture.",
    "I used Demo's open-source Python SDK and read how your streaming ingestion handles late events. This role's data work is exactly what I want to learn more about.",
    "I know your team uses Kafka for everything, so I would fit right in.",
]
WEIGHT = {
    "verified specific": 3,
    "role fit": 2,
    "learning": 1,
    "neutral": 0,
    "generic praise": -2,
    "unverified process claim": -3,
}


def classify(sentence):
    low = sentence.lower()
    if any(marker in low for marker in PROCESS):
        return "unverified process claim"
    if any(fact in low for fact in BRIEF):
        return "verified specific"
    if any(marker in low for marker in GENERIC):
        return "generic praise"
    if any(marker in low for marker in ROLE):
        return "role fit"
    if any(marker in low for marker in LEARN):
        return "learning"
    return "neutral"


for number, answer in enumerate(CASES, 1):
    sentences = [part.strip() for part in answer.split(".") if part.strip()]
    labels = [classify(sentence) for sentence in sentences]
    score = sum(WEIGHT[label] for label in labels)
    has_fact = "verified specific" in labels
    has_role = "role fit" in labels
    has_process = "unverified process claim" in labels
    if has_process:
        verdict = "risky: you claim inside knowledge"
    elif not has_fact:
        verdict = "revise: add a verified specific"
    elif not has_role:
        verdict = "revise: connect the fact to the role"
    else:
        verdict = "strong"
    print(f"{number}. {answer}")
    print(f"   labels: {', '.join(labels)}")
    print(f"   score {score:+d} -> {verdict}")""",
        "line_notes": [
            "The brief stands in for what you actually verified: a product page, a blog post or the JD - never a rumour.",
            "The process check runs before the fact check: asserting inside knowledge is risky even when the fact is true.",
            "Generic praise gets a negative weight because it is transferable to any company.",
            "The score is a prompt for revision, not a measure of enthusiasm.",
            "Splitting on '.' is deliberately naive; it breaks on 'Node.js' and is the debugging case below.",
            "The verdict names the next edit, not just a grade.",
        ],
        "expected_output": """1. I want to join Demo because it is a market leader with great culture.
   labels: generic praise
   score -2 -> revise: add a verified specific
2. I used Demo's open-source Python SDK and read how your streaming ingestion handles late events. This role's data work is exactly what I want to learn more about.
   labels: verified specific, role fit
   score +5 -> strong
3. I know your team uses Kafka for everything, so I would fit right in.
   labels: unverified process claim
   score -3 -> risky: you claim inside knowledge""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Add a sentence with 'Node.js' to the second answer and the label list changes: "
            "the naive split on '.' cuts 'Node.js' into 'Node' and 'js', so the second fragment "
            "is labelled neutral and a verified fact can be lost. Diagnose by printing the "
            "sentence list before the labels. Fix the split with a regex on sentence boundaries "
            "followed by whitespace and a capital, or normalise known abbreviations first. "
            "Re-run all three cases and confirm the strong answer is still strong. The same bug "
            "appears with 'Python 3.11' and company names ending in 'Ltd.' - any abbreviation "
            "with a period."
        ),
        "followups": [
            {
                "q": "What if you cannot find anything specific?",
                "a": "Say so honestly and use the job description instead: one requirement you can already do, one you would learn. Then ask a real question at the end to get the specific you lacked. Do not invent a fact or recite marketing - an unverifiable claim is worse than an admitted gap, and the interviewer may work at the company and know the truth.",
            },
            {
                "q": "How do you avoid reciting marketing?",
                "a": "Quote something you used or read, not an adjective, and then say what it means for the role. 'Your SDK streams ingestion incrementally, which is the same problem I solved with chunk metadata' is different from 'you are a leading innovator'. Marketing describes the company to everyone; a specific describes your connection to it.",
            },
            {
                "q": "What if the company has no public engineering blog?",
                "a": "Use the product, the docs, the changelog, an open-source repository or the job description. One verified fact is enough. The evidence policy in the repo is the model: VERIFIED comes from the company's own domain, REPORTED from material the user supplied, and PREDICTED is labelled as a prediction - never presented as inside knowledge.",
            },
            {
                "q": "How is 'why this company' different from 'why this role'?",
                "a": "Company is about the product, mission and engineering culture; role is about the daily work and your fit for it. The strong answer does both in one breath: the company fact is the hook, the role link is the payoff. If you only do the company, you sound like a fan; if you only do the role, you could be talking to any employer.",
            },
            {
                "q": "Why is prestige a weak reason?",
                "a": "Because it is about you, not them, and it transfers to every company with a logo. The interviewer learns nothing about your fit and you learn nothing about the job. It also predicts a bad surprise: people who join for prestige are unhappy when the actual work is ordinary. Replace it with something you used or read and what you want to do with it.",
            },
        ],
        "spoken_answer": (
            "I try to give one verified specific, one role link and one learning goal. For "
            "example: I used your open-source SDK, and the way it streams ingestion handles late "
            "events is the same problem I hit when I built my RAG pipeline, which is why this "
            "role's data work interests me. If I cannot verify something, I do not say it - I use "
            "the job description instead. And I never claim to know your process or your team's "
            "internals, even when I have read a candidate report, because that is reported "
            "evidence, not inside knowledge."
        ),
        "project_drill": [
            {
                "q": "app/coach/company.py's docstring defines VERIFIED, REPORTED and PREDICTED. How should that change your 'why this company' answer?",
                "a": "Say only what you can actually verify, and label the rest. VERIFIED is text from the company's own domain that explicitly documents its process or technology; REPORTED is material the user supplied, quoted without claiming the company endorses it; PREDICTED is generated from the JD and tech stack and always labelled. In an answer that means: one official fact, and if you mention a candidate report, attribute it - 'I read a report that...'. Never upgrade a rumour to inside knowledge.",
            },
            {
                "q": "company.py's research_company extracts tech terms with _detect_tech, process sentences with _process_sentences and headings with _headings. What is a 'verified specific' in practice?",
                "a": "A named product, technology or process statement that came from an official page and has a source URL - exactly what those extractors keep. Headings become products, tech terms become the stack, and sentences containing 'interview' plus 'round/stage/process/assessment' become the process notes. A specific you can point to is defensible; a vibe is not.",
            },
            {
                "q": "company.py's evidence_counts returns counts in the order VERIFIED, REPORTED, PREDICTED. Why that order?",
                "a": "It is the confidence order: a company statement beats a candidate report, which beats a prediction. The same order should shape your answer - lead with what you verified, hedge what you only read, and never present a prediction as fact. If you only have REPORTED evidence, say where it came from.",
            },
            {
                "q": "projects.py's proj-why-hire-you lists 'Why this company?' as a follow-up. Why does that question follow the why-hire answer?",
                "a": "Because a why-hire answer makes a role-fit claim, and the natural check is 'why here rather than anywhere?'. The follow-up is the interviewer testing whether the fit is specific to this company or a generic pitch. Preparing the two answers together keeps them consistent: the company fact should support the role claim, not contradict it.",
            },
            {
                "q": "company.py's _predicted_questions uses skills.extract_skills(jd_text) and topics_for_skills to generate questions. Why does that make the JD the best source for role fit?",
                "a": "Because the JD is the company's own statement of what the role needs, and the repo already treats it as the bridge between a job and your skills: extract the skills, map them to curriculum topics, then predict the questions. Your 'why this company' answer can use the same bridge - pick a JD requirement, match it to a project, and say what you want to learn next. That is role fit with evidence.",
            },
        ],
        "exercise": (
            "Run the checker. Add a sentence that mentions a brief fact but no role link and "
            "watch the verdict become 'connect the fact to the role'. Then add one sentence that "
            "does the link and confirm the answer turns strong."
        ),
        "common_errors": [
            "Reciting the About page.",
            "'I want to work for a reputed company' - true of every company.",
            "Claiming to know their process from a candidate blog.",
            "Mentioning a fact you cannot source.",
            "Ignoring the role entirely.",
            "Three shallow facts instead of one you actually used.",
        ],
        "modifications": [
            "Make BRIEF company-specific: right now a fact about another company would still score as verified.",
            "Add a stage weight: the same salary question is different in round one and at the offer.",
            "Print which brief fact matched so you can check the source.",
        ],
        "challenge": (
            "Take one company you are applying to, collect three official facts with URLs, "
            "write a 60-second answer, then mark every sentence verified, reported or predicted "
            "and delete anything you cannot source."
        ),
        "interview": [
            {"q": "Why do you want to join us?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What do you know about our company?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Why this role rather than another?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "hr-gap": {
        "depth": "full",
        "intro": (
            "In one sentence: explain the gap in one factual line, say what you did meanwhile, "
            "show you are ready now, and move to the role - no apology, no invented job. This "
            "lesson is a short rubric you can run on your own answer."
        ),
        "what": (
            "A gap is any period without employment: study, family, health, job search, "
            "relocation. The answer has four jobs: account for the time, state what you did to "
            "stay current, show readiness, and return to the role. It is not a confession and "
            "not a second resume."
        ),
        "why": (
            "Because gaps are normal, and the interviewer is checking for consistency and "
            "honesty, not perfection. A vague or defensive answer creates doubt; a short factual "
            "one removes it. Over-sharing makes the conversation about your private life, and "
            "inventing a job fails a background check and costs the offer."
        ),
        "where": [
            "The screening call",
            "The HR round",
            "Background verification",
            "A career switch",
            "A study gap during MCA",
            "Returning after family time",
        ],
        "how": [
            "Put the timeline in one line.",
            "Give a factual reason, or 'personal reasons' if you prefer privacy.",
            "Say what you did: course, project, certification, open source, volunteering, practice.",
            "Show readiness: available, current skills, why now.",
            "Connect to the role.",
            "Keep it to 20-40 seconds.",
            "Do not apologise or invent.",
            "If asked for more, answer once and return to the work.",
        ],
        "tradeoffs": [
            "Honesty vs privacy: health and family detail are optional; you choose how much.",
            "Brevity vs context: too short sounds evasive, too long overshares.",
            "Staying current vs claiming productivity: one real course beats a list.",
            "Forward vs defensive: the more you explain, the more it sounds like a problem.",
            "Study gap vs career gap: the same structure, different content.",
            "Saying 'I did nothing' vs inventing: honesty costs a little now and saves trust later.",
        ],
        "architecture": [
            "timeline -> one-line reason -> activity -> readiness -> role",
            "rubric: brief, factual, current, ready, forward, no apology, no overshare",
            "priority: trust first (apology, privacy), then content",
        ],
        "worked_example": (
            "The first answer is 26 words and scores 6/7: reason, activity and readiness are all "
            "there, but it never mentions the role, so the verdict is 'connect to the role'. The "
            "second is 12 words and scores 2/7 - 'unfortunately' and 'sorry' frame the gap as a "
            "fault, and there is no activity or readiness - so the first fix is 'cut the "
            "apology'. The third is 20 words and scores 7/7: study reason, two projects, "
            "immediate availability and a role link. Longer is not better; the second answer "
            "would get worse if it added detail before fixing the apology."
        ),
        "skeleton": """REASON = ("family", "studied", "course", "job search", "personal reasons")
CURRENT = ("project", "course", "built", "studied")
READY = ("ready", "available", "can start", "immediately")
APOLOGY = ("sorry", "unfortunately")
FORWARD = ("this role", "your team")
CASES = [
    "I took eight months off for family reasons. I kept coding: I finished a RAG project and a course, and I am ready to start now.",
    "Unfortunately I had a gap because things were hard. Sorry about that.",
    "During my MCA I was studying, and I built two projects. I am available immediately and excited about this role.",
]
# TODO: check brief, reason, current, ready, forward, apology-free
# TODO: print one row per answer with the first fix
""",
        "implementation": """REASON = ("family", "health", "studied", "studying", "course", "job search", "relocated", "exam", "personal reasons")
CURRENT = ("kept coding", "project", "course", "certification", "built", "studied", "volunteer", "open source", "practised")
READY = ("ready", "available", "can start", "now", "immediately")
APOLOGY = ("sorry", "unfortunately", "i regret", "apologies")
OVERSHARE = ("depression", "divorce", "hospital", "salary", "conflict with", "manager was")
FORWARD = ("this role", "the role", "position", "your team", "contribute")
CASES = [
    "I took eight months off for family reasons. I kept coding: I finished a RAG project and a course, and I am ready to start now.",
    "Unfortunately I had a gap because things were hard. Sorry about that.",
    "During my MCA I was studying, and I built two projects. I am available immediately and excited about this role.",
]
CHECK_ORDER = ("brief", "apology-free", "no overshare", "reason", "current", "ready", "forward")
VERDICT = {
    "brief": "cut it shorter",
    "apology-free": "cut the apology",
    "no overshare": "leave the private detail out",
    "reason": "state a factual reason",
    "current": "add what you did meanwhile",
    "ready": "say why you are ready now",
    "forward": "connect to the role",
}

for number, answer in enumerate(CASES, 1):
    low = answer.lower()
    words = len(answer.split())
    checks = {
        "brief": words <= 60,
        "apology-free": not any(marker in low for marker in APOLOGY),
        "no overshare": not any(marker in low for marker in OVERSHARE),
        "reason": any(marker in low for marker in REASON),
        "current": any(marker in low for marker in CURRENT),
        "ready": any(marker in low for marker in READY),
        "forward": any(marker in low for marker in FORWARD),
    }
    missing = [name for name in CHECK_ORDER if not checks[name]]
    score = sum(checks.values())
    verdict = VERDICT[missing[0]] if missing else "strong"
    row = " ".join(f"{name}={'Y' if checks[name] else 'N'}" for name in CHECK_ORDER)
    print(f"{number}. {answer}")
    print(f"   {words:2d} words  {row}  {score}/7 -> {verdict}")""",
        "line_notes": [
            "A gap answer is checks, not a story: the interviewer wants the timeline to make sense.",
            "The reason list accepts 'personal reasons': you are not required to disclose health or family detail.",
            "The apology check is separate from the reason check: 'unfortunately' can be factual tone, but 'sorry' frames the gap as a fault.",
            "The overshare list is a gentle prompt, not a moral judgement: some interviewers need to know, most do not.",
            "The word limit is deliberately short: 60 words is already about 25 seconds.",
            "The verdict picks the first missing check in a deliberate order: apology and privacy before content, because they cost the most trust.",
        ],
        "expected_output": """1. I took eight months off for family reasons. I kept coding: I finished a RAG project and a course, and I am ready to start now.
   26 words  brief=Y apology-free=Y no overshare=Y reason=Y current=Y ready=Y forward=N  6/7 -> connect to the role
2. Unfortunately I had a gap because things were hard. Sorry about that.
   12 words  brief=Y apology-free=N no overshare=Y reason=N current=N ready=N forward=N  2/7 -> cut the apology
3. During my MCA I was studying, and I built two projects. I am available immediately and excited about this role.
   20 words  brief=Y apology-free=Y no overshare=Y reason=Y current=Y ready=Y forward=Y  7/7 -> strong""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate scores 2/7 and responds by adding detail: a diagnosis, a long "
            "explanation and another apology. The next run is 90 words with apology-free=N, so "
            "it is worse - the brief check now fails and the content checks barely move. "
            "Diagnose by reading the row, not the story: brief and apology-free are the failing "
            "checks. Fix by cutting to one factual sentence, one activity, one readiness line "
            "and a link to the role. Re-run and compare the score before and after: more detail "
            "is not more honest."
        ),
        "followups": [
            {
                "q": "Do you have to say why the gap happened?",
                "a": "You need enough for the timeline to make sense, not the intimate version. 'I took time for family reasons' or 'personal reasons' is a complete answer; a sentence about what you did and why you are ready now does the rest. If the reason is ordinary - study, job search, relocation - say it plainly. The interviewer is checking consistency, not prying.",
            },
            {
                "q": "What if the gap was for health?",
                "a": "'Health reasons' is enough, and you choose how much more to say. The same brevity rules apply: one line, what you did when you could, readiness now. You do not owe a diagnosis to an employer, and an answer that stays private is not dishonest. If you need an accommodation, that is a separate conversation after the offer.",
            },
            {
                "q": "What if you did nothing during the gap?",
                "a": "Say so honestly, then say what you learned about what you want - and start something now, even a small course or project, so the answer has a present tense. Do not invent activity; it is easy to check and expensive to defend. The gap is a fact, the inactivity is a fact, and the forward line is what you control.",
            },
            {
                "q": "How do you handle a gap during MCA?",
                "a": "It is study time, so say it plainly: 'During my MCA I was studying, and I built two projects.' Distance mode may explain why you can work full-time - the repo's tell-me-about-yourself answer uses exactly that framing - but do not over-explain the degree. Point at the projects, then at the role.",
            },
            {
                "q": "What about a career switch?",
                "a": "Frame it as a transition, not a gap: what you did before, the transferable skills, the deliberate learning, and why now. The same structure applies - brief, factual, current, ready, forward - but the reason is positive: you chose the move. Avoid criticising the old field or employer.",
            },
        ],
        "spoken_answer": (
            "I keep it to four lines. First the timeline: I took eight months off for family "
            "reasons. Second what I did: I kept coding, finished a RAG project and a course. "
            "Third readiness: I am available now and the stack is current. Fourth the role: "
            "that is why this position's retrieval work is the right next step. I do not "
            "apologise, I do not invent a job, and I do not share more than I choose to. If the "
            "interviewer asks a follow-up I answer it once and go back to the work."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/extended.py's hr-gap topic says 'No apology or fabricated job.' Why is a fabricated job worse than a gap?",
                "a": "Because it is checkable and it converts an ordinary gap into a trust problem. Background verification, a reference call or a simple date question can expose it, and the interviewer will not know which of your other claims to believe. A gap with a short honest explanation is unremarkable; a fake employer is disqualifying. The rubric in this lesson checks the apology and the overshare before the content for the same reason: trust is the first thing to protect.",
            },
            {
                "q": "app/coach/gaps.py's docstring promises that the report never invents a requirement to make the gap list look fuller. How does that principle apply to an employment gap?",
                "a": "State only what happened. Do not inflate a short course into a job, a family break into consulting, or a project into an internship. The gap report leaves a requirement visible when a job does not state it; the gap answer leaves the period visible when there is nothing to add. Honesty about the absence is the same design choice in both places.",
            },
            {
                "q": "gaps.py reads only DiscoveredJob.requirements, company and source_key rather than whole rows. What does that teach about a gap answer?",
                "a": "Relevance. The report needs three fields to answer its question and nothing else; a gap answer needs the timeline, one activity and readiness, and nothing else. Every extra sentence is context the listener has to carry, and it invites questions you may not want. Load only what the question needs - in SQL and in speech.",
            },
            {
                "q": "app/coach/evaluation.py penalises FILLERS and gives a structure bonus only inside the 55-300 word band. How does that relate to 'brief'?",
                "a": "It shows that the rubric rewards shape, not length. Below 55 words you lose the band bonus because you may not have said enough; above 300 you lose it because you probably padded. For a gap answer the useful zone is even shorter - 20 to 40 seconds - so the same instinct applies: a clear structure with no fillers beats a long explanation. Apologies and 'unfortunately' are fillers with a cost.",
            },
            {
                "q": "projects.py's hr-tell-me-about-yourself says 'Do not claim professional experience.' How is the gap answer a smaller version of that?",
                "a": "Both are honesty tests about your history. The intro answer states fresher status and points at projects; the gap answer states the period and points at activity and readiness. Neither should imply years you do not have or a job you did not do. The difference is scope: the intro is the whole story, the gap is one interval.",
            },
        ],
        "exercise": (
            "Run the rubric unchanged. Rewrite the second answer to reach at least 6/7 without "
            "adding more than 20 words, then check which checks moved first."
        ),
        "common_errors": [
            "'I had nothing else to do' - dismissive and vague.",
            "Over-explaining the reason.",
            "Apologising repeatedly.",
            "Inventing an internship or a freelance client.",
            "Listing activity with no result.",
            "Forgetting to say you are available.",
        ],
        "modifications": [
            "Add a timeline check: parse start and end dates and flag an unexplained month.",
            "Lower the word limit to 40 and see which answers break.",
            "Add a 'why now' marker set and see how many answers really have one.",
        ],
        "challenge": (
            "Write your own gap answer in under 60 words, run it, then have a peer ask one "
            "follow-up. If your answer gets defensive, cut it."
        ),
        "interview": [
            {"q": "What were you doing between these dates?", "company": "TCS", "evidence": "COMMON PATTERN"},
            {"q": "Why is there a gap in your resume?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "Why are you switching fields now?", "company": "Accenture", "evidence": "COMMON PATTERN"},
        ],
    },
    "hr-leadership": {
        "depth": "full",
        "intro": (
            "In one sentence: leadership in an interview is influence without authority - you "
            "saw a problem, decided something, moved other people, and there was an outcome. "
            "This lesson shows a scope ladder, the repo's STAR markers, and the follow-ups."
        ),
        "what": (
            "Not a title. For a fresher it is a college project you coordinated, a junior you "
            "mentored, a component you owned, a hackathon team you organised. The story has a "
            "situation, a stake, the people you influenced, the decision you made, the action, "
            "the outcome and a reflection."
        ),
        "why": (
            "Because teams need people who move work without waiting for permission, and the "
            "interviewer is testing initiative, ownership and how you work with people. It is "
            "also the question where candidates accidentally describe participation ('I "
            "helped') instead of leadership ('I decided'). A concrete story is the only proof; "
            "a title is not."
        ),
        "where": [
            "A college project",
            "A hackathon",
            "Open-source contribution",
            "An internship",
            "Mentoring a junior",
            "Owning a component on a team",
        ],
        "how": [
            "Pick one moment with a real stake.",
            "State the situation in two lines.",
            "Name who needed convincing or coordinating.",
            "Say what you decided and why.",
            "Describe what you did: coordinated, mentored, executed.",
            "Give the outcome, with a number if you have one.",
            "Say what you would do differently.",
            "Keep 'I' for your actions and 'we' for the result.",
        ],
        "tradeoffs": [
            "Credit vs team: 'I' for actions, 'we' for the outcome; stealing credit is noticed.",
            "Humility vs ownership: underclaiming hides leadership, overclaiming is checked in the follow-up.",
            "Title vs scope: a small real story beats a big title with no detail.",
            "Process vs outcome: describe both, but let the outcome anchor it.",
            "Success vs failure: a failed project owned well can show more than a fake success.",
            "Detail vs brevity: one minute of specifics beats five of context.",
        ],
        "architecture": [
            "situation -> stake -> people -> decision -> action -> outcome -> reflection",
            "scope ladder: execute < coordinate < mentor < decide",
            "evidence: 'I decided', 'I convinced', a before/after, a number",
            "checker: rung counts, passive penalty, outcome check",
        ],
        "worked_example": (
            "The first story hits decide=1 and coordinate=1 with an outcome, so it scores 5 and "
            "reads as leadership: you split the work and convinced teammates to switch. The "
            "second is only 'I was involved ... helped' - passive=1, no rung, no outcome - so it "
            "is thin: participation, not ownership. The third hits decide and coordinate with "
            "'presented on time', also leadership. The ladder is the point: deciding is worth "
            "more than executing because it is the part that required influence, and the outcome "
            "check stops 'busy' from counting as 'led'."
        ),
        "skeleton": """RUNGS = (
    ("decide", 3, ("i decided", "i chose", "i proposed", "i convinced")),
    ("coordinate", 2, ("i coordinated", "i split", "i assigned")),
    ("mentor", 2, ("i mentored", "i reviewed", "i taught")),
    ("execute", 1, ("i built", "i wrote", "i fixed")),
)
PASSIVE = ("i helped", "i was involved", "the team did")
OUTCOME = ("shipped", "on time", "reduced", "presented")
CASES = [
    "In my college project the team missed the deadline, so I split the work and I convinced two teammates to switch tasks, and we shipped a week late but complete.",
    "I was involved in a project and helped the team.",
]
# TODO: count rungs, penalise passive, check outcome, verdict
""",
        "implementation": """RUNGS = (
    ("decide", 3, ("i decided", "i chose", "i proposed", "i convinced", "i recommended", "i argued")),
    ("coordinate", 2, ("i coordinated", "i organised", "i organized", "i scheduled", "i split", "i assigned")),
    ("mentor", 2, ("i mentored", "i reviewed", "i taught", "i onboarded")),
    ("execute", 1, ("i built", "i wrote", "i coded", "i implemented", "i fixed")),
)
PASSIVE = ("i helped", "i participated", "i was involved", "the team did", "we just")
OUTCOME = ("shipped", "on time", "complete", "result", "reduced", "won", "grade", "presented", "a week late")
CASES = [
    "In my college project the team missed the deadline, so I split the work and I convinced two teammates to switch tasks, and we shipped a week late but complete.",
    "I was involved in a project and helped the team.",
    "When the demo broke, I decided to freeze features and I coordinated the handoff; we still presented on time.",
]

for number, answer in enumerate(CASES, 1):
    low = answer.lower()
    counts = {name: sum(low.count(marker) for marker in markers) for name, _weight, markers in RUNGS}
    passive = sum(low.count(marker) for marker in PASSIVE)
    outcome = any(marker in low for marker in OUTCOME)
    score = sum(weight * min(2, counts[name]) for name, weight, _markers in RUNGS) - passive
    if passive and score <= 0:
        verdict = "thin: participation, not ownership"
    elif not counts["decide"]:
        verdict = "add the decision you made"
    elif not outcome:
        verdict = "add the outcome"
    else:
        verdict = "leadership story"
    ladder = " ".join(f"{name}={counts[name]}" for name, _weight, _markers in RUNGS)
    print(f"{number}. {answer}")
    print(f"   {ladder} passive={passive} outcome={'Y' if outcome else 'N'} score={score} -> {verdict}")""",
        "line_notes": [
            "The ladder ranks decisions above execution: doing the task is necessary but not leadership.",
            "Passive markers are subtracted once, so a story can still recover with a decision.",
            "The outcome check is separate: influence without a result is just activity.",
            "Counts are capped at two per rung so one repeated verb cannot dominate.",
            "The matcher is literal: 'convinced two teammates' without 'I' does not count - a real limitation, not a feature.",
            "The same story told with 'we' sounds collaborative and scores as ownership only when 'I decided' appears.",
        ],
        "expected_output": """1. In my college project the team missed the deadline, so I split the work and I convinced two teammates to switch tasks, and we shipped a week late but complete.
   decide=1 coordinate=1 mentor=0 execute=0 passive=0 outcome=Y score=5 -> leadership story
2. I was involved in a project and helped the team.
   decide=0 coordinate=0 mentor=0 execute=0 passive=1 outcome=N score=-1 -> thin: participation, not ownership
3. When the demo broke, I decided to freeze features and I coordinated the handoff; we still presented on time.
   decide=1 coordinate=1 mentor=0 execute=0 passive=0 outcome=Y score=5 -> leadership story""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A candidate's story is full of 'we': 'we decided, we split the work, we shipped'. "
            "The ladder shows decide=0 coordinate=0 score=0 and the verdict 'add the decision "
            "you made'. Do not fix it by adding 'I decided' to a decision the team made; fix the "
            "story by finding the moment you personally proposed or chose something and saying "
            "what you did. Diagnose with one question: what would not have happened without me? "
            "If the answer is nothing, pick another story. Re-run and check that the outcome "
            "line still reads naturally."
        ),
        "followups": [
            {
                "q": "What if you have never led anyone?",
                "a": "You probably have, without the title: a project where you split work, a junior you unblocked, a component you owned, an event you organised. Leadership is influence, not a manager label - the repo's topic says exactly that. Pick the smallest real example and describe the decision and the outcome. A small true story beats a big vague one.",
            },
            {
                "q": "How do you take credit without stealing it?",
                "a": "Use 'I' for your actions and 'we' for the result: 'I proposed the split, the team shipped it'. Name what others did when it matters. The interviewer is checking both ownership and honesty; a story where you did everything is as suspicious as one where you did nothing. The rung counter rewards decide and coordinate, not solo execution for its own sake.",
            },
            {
                "q": "What if the project failed?",
                "a": "Own the decision, describe the recovery and name the lesson - a failed project with ownership is a stronger leadership answer than a fake success. Say what you decided, what you expected, what happened, and what you changed next time. Do not blame the team or the deadline. The outcome check can be a negative outcome if you state it as one.",
            },
            {
                "q": "How do you show impact without metrics?",
                "a": "Use a concrete before/after: the deadline was missed and then met, the demo was broken and then presented, a junior was stuck and then shipped. Artefacts count - a merged pull request, a document others used, a released feature. If you have a number, use it; if not, describe the change precisely rather than inflating it.",
            },
            {
                "q": "Why do interviewers ask freshers about leadership?",
                "a": "Because they are hiring for initiative and collaboration, not for a manager title. They want to know whether you can move a group without authority, whether you own outcomes and whether people like working with you. The answer is evidence for that prediction, and the follow-ups - 'what would you do differently?' - test whether the story is really yours.",
            },
        ],
        "spoken_answer": (
            "For leadership I use one small, real story. In a college project we were going to "
            "miss the deadline, so I split the remaining work, convinced two teammates to switch "
            "tasks, and we shipped a week late but complete. I say what I decided and what the "
            "outcome was, and I keep 'we' for the result. If I have no formal title, I say that - "
            "leadership is influence, not a label. Then I add what I would do differently, "
            "because that is where the interviewer sees whether I actually own it."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/extended.py's hr-leadership topic has the summary 'Influence without authority, ownership, impact.' Why are all three needed?",
                "a": "Influence without authority is the mechanism - you moved people who did not report to you. Ownership is the agency - you did not wait for permission. Impact is the evidence - something changed. A story with influence but no impact is activity; impact without ownership is luck; ownership without influence is solo work. The ladder in this lesson scores the middle rung (coordinate/decide) precisely because that is the influence part.",
            },
            {
                "q": "evaluation.py's STAR_MARKERS includes 'my role' and 'i decided'. Why do those two markers matter more than 'action'?",
                "a": "Because they locate the story in you. 'Action' can describe the team, but 'my role' and 'I decided' cannot be said without claiming something. The rubric uses them as structure signals, not proof - you can say 'I decided' about a decision that was really the team's - but they are the right prompt: if neither appears, the answer is probably a 'we' story with no ownership.",
            },
            {
                "q": "evaluation.py's ORDER_MARKERS rewards first/then/finally, and structure scores higher when they appear. Why does order matter in a leadership story?",
                "a": "Because influence is a sequence: the problem, who you convinced, the decision, the action, the result. Out of order it becomes a blur of activity. The rubric's structure dimension rewards that shape, and so does a listener: they need to know what you changed and what happened, in that order. The ladder in this lesson adds the same idea numerically.",
            },
            {
                "q": "projects.py's proj-why-hire-you says 'I debug systematically and I document what I do, which matters for a team.' Why does that count as leadership evidence?",
                "a": "Because documentation and systematic debugging scale your work to other people - it is influence without authority. You are not managing anyone, but you are making the team's work legible and reusable. In the ladder terms it is closer to coordinate/mentor than execute. A leadership answer can use that: 'I wrote the debugging notes the team used for the next incident.'",
            },
            {
                "q": "proj-jolly-mady-walkthrough's advanced answer says to instrument the pipeline and inspect failures instead of guessing. How is that ownership?",
                "a": "Because it is the difference between doing an assigned task and owning the outcome. You add logging, form a hypothesis, check where retrieval failed, and change the right layer - that is a decision about how the work should be done, not just execution. In an interview, that story shows the decide rung with a real technical outcome, which is exactly what the question is for.",
            },
        ],
        "exercise": (
            "Run the ladder. Rewrite the passive case into a leadership story with at least one "
            "decision and one outcome, then check that the ladder shows decide >= 1 and "
            "outcome=Y."
        ),
        "common_errors": [
            "'We' only - no personal decision.",
            "A title with no action or outcome.",
            "Describing helping or attendance as leading.",
            "No outcome at all.",
            "Blaming the team.",
            "Claiming the whole team's work as your own.",
        ],
        "modifications": [
            "Add a failure case and a reflection check.",
            "Weight mentor higher for a role that mentors.",
            "Print the matched markers, not just the counts.",
        ],
        "challenge": (
            "Write three versions of the same story - execute, coordinate, decide - and ask a "
            "peer which one they would hire. Then check which rung the original story actually "
            "reached."
        ),
        "interview": [
            {"q": "Tell me about a time you led a team.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Describe a time you took initiative without being asked.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How did you handle a conflict in your project team?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "hr-question": {
        "depth": "full",
        "intro": (
            "In one sentence: your questions are part of the interview - they show what you "
            "value, how you listen and whether you understand the role. This lesson sorts "
            "questions by what they buy you and shows which ones waste the slot."
        ),
        "what": (
            "At the end of most interviews you get to ask. Good questions are about the work, "
            "the team and success; weak ones are answered on the website or are premature "
            "(salary in round one); bad ones signal you did not prepare. The questions are also "
            "how you decide whether to accept."
        ),
        "why": (
            "Because an interview is two-way, and the questions are the only part you control "
            "completely. They can turn a generic round into a specific conversation, and they "
            "collect information you cannot get from the site - on-call, code review, feedback, "
            "what success means. A prepared question also protects you from accepting a job you "
            "do not understand."
        ),
        "where": [
            "The end of the HR round",
            "The reverse interview",
            "The final manager round",
            "The offer discussion",
            "The follow-up email",
        ],
        "how": [
            "Prepare five questions.",
            "Rank them by what you actually need to know.",
            "Ask two or three, not ten.",
            "Tailor to the round: team questions to the manager, process questions to HR.",
            "Listen to the answer and follow up once.",
            "Avoid what the website or JD already answers.",
            "Leave salary for the offer stage unless they raise it.",
            "Take notes afterwards.",
        ],
        "tradeoffs": [
            "Salary vs learning in round one: a fair question at the wrong time.",
            "Challenging vs polite: a hard question phrased as curiosity is fine.",
            "Many questions vs listening: two good ones and a follow-up beat a list.",
            "Generic vs specific: specific shows preparation, generic is filler.",
            "Team vs self: on-call and feedback are about both.",
            "Asking nothing vs asking something: nothing looks disengaged; a website question looks unprepared.",
        ],
        "architecture": [
            "research (company.py evidence) -> role/JD -> your open uncertainties -> question -> follow-up from the answer",
            "classifier: work / team / logistics / website",
            "weights: stage-dependent",
        ],
        "worked_example": (
            "The sorter puts the four work and team questions at +3 - success in six months, "
            "code review, on-call and the hardest part - the two logistics questions at 0 - "
            "salary and leave - and the two website questions at -3 - what the company does and "
            "whether it is a market leader. The shortlist is the first three positive ones. The "
            "zero is not a ban: salary is a legitimate question at the offer stage, and leave "
            "belongs there too. The -3 is the real waste: the website already answers it."
        ),
        "skeleton": """QUESTIONS = [
    "What does success look like in six months?",
    "What is the salary band?",
    "What does your company do?",
]
CATEGORIES = (
    ("work", 3, ("success", "hardest", "priorities")),
    ("team", 3, ("review", "on-call", "feedback")),
    ("logistics", 0, ("salary", "leave")),
    ("website", -3, ("market leader", "founded")),
)
# TODO: classify, rank, print a shortlist
""",
        "implementation": """QUESTIONS = [
    "What does success look like in six months?",
    "How does the team review code?",
    "What is the on-call rotation like?",
    "What is the salary band?",
    "How many leave days do I get?",
    "What does your company do?",
    "What is the hardest part of this role?",
    "Are you a market leader?",
]
CATEGORIES = (
    ("work", 3, ("success", "six months", "hardest", "day to day", "first 90", "priorities")),
    ("team", 3, ("review", "on-call", "feedback", "mentor", "deploy", "standup", "pair")),
    ("logistics", 0, ("salary", "leave", "notice", "bond", "remote", "compensation")),
    ("website", -3, ("what does your company do", "market leader", "founded", "employees")),
)


def classify(question):
    low = question.lower()
    for name, weight, markers in CATEGORIES:
        if any(marker in low for marker in markers):
            return name, weight
    return "open", 1


ranked = sorted(((classify(question), question) for question in QUESTIONS), key=lambda row: -row[0][1])
print("ranked questions:")
for place, ((name, weight), question) in enumerate(ranked, 1):
    print(f"{place}. [{name:9s}] {weight:+d}  {question}")
shortlist = [question for (_name, weight), question in ranked if weight > 0][:3]
print("ask first:", " | ".join(shortlist))""",
        "line_notes": [
            "The weights encode stage, not worth: salary is a fair question at the offer stage, a weak one in the first round.",
            "Stable sorting keeps the original order within a weight, so the list is deterministic.",
            "A question is classified by its first matching marker: 'What is the salary for this role?' is logistics, not work.",
            "The shortlist only includes positive weights; the rest stay visible for learning.",
            "The classifier is a heuristic: 'What is the hardest part of the role?' is work because of 'hardest', not because of the word 'role'.",
            "Asking nothing is worse than asking something generic, which is worse than asking about the work.",
        ],
        "expected_output": """ranked questions:
1. [work     ] +3  What does success look like in six months?
2. [team     ] +3  How does the team review code?
3. [team     ] +3  What is the on-call rotation like?
4. [work     ] +3  What is the hardest part of this role?
5. [logistics] +0  What is the salary band?
6. [logistics] +0  How many leave days do I get?
7. [website  ] -3  What does your company do?
8. [website  ] -3  Are you a market leader?
ask first: What does success look like in six months? | How does the team review code? | What is the on-call rotation like?""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "'Are you a market leader?' scores -3, and the candidate meant it as flattery. "
            "Diagnose: the question is about the company's self-image, is answered on the "
            "website, and yields no information about your work. Fix it by asking about the "
            "team's hardest problem or what success looks like - both score +3. If you genuinely "
            "want to understand the business, ask 'What is the hardest problem the team is "
            "working on right now?', which is about work, not marketing."
        ),
        "followups": [
            {
                "q": "Is it bad to ask about salary in the first round?",
                "a": "Usually yes, unless the interviewer raises it. In round one you are being assessed on fit and the company is assessing you; the offer stage is where numbers belong. The topic's guidance says the same: avoid salary in the first round unless asked. If they ask first, give a researched range with flexibility rather than a single number.",
            },
            {
                "q": "What if the interviewer answered all your questions?",
                "a": "Say so and ask one broader one - what success looks like, or how the team gives feedback - rather than manufacturing a list. An honest 'you covered my questions, one more thing I am curious about...' is fine. Do not ask a question you know was answered; it shows you were not listening.",
            },
            {
                "q": "How do you ask about work-life balance without sounding disengaged?",
                "a": "Ask about specifics, not the slogan: the on-call rotation, a typical week, how deadlines are set and what happens when they slip. That reads as diligence, not reluctance. 'Is work-life balance good?' invites a yes; 'What does the on-call week look like?' gets information you can use.",
            },
            {
                "q": "What is a good question for a fresher to ask?",
                "a": "How juniors get feedback, what success in six months looks like, and how code review works. Those three tell you whether you will grow and whether the team is healthy. They are also answerable by a real manager in a way the website cannot fake. Pick the one you care about most and follow up on the answer.",
            },
            {
                "q": "How do you follow up after the interview?",
                "a": "A short thank-you that references one specific thing from the conversation - a problem they described, an answer you want to add to - and nothing else. Not a repeat of your resume, not a paragraph. If you forgot to ask something important, one line asking it is acceptable; a second email with more questions is not.",
            },
        ],
        "spoken_answer": (
            "I come with five questions and ask two or three. I prioritise the work: what "
            "success looks like in six months, how the team reviews code, what on-call is like, "
            "and what the hardest part of the role is. I avoid what the website or the job "
            "description already answers, and I leave salary for the offer stage unless they "
            "raise it. Then I listen and follow up once. The questions are also for me - they "
            "are how I decide whether to accept - so I take notes afterwards."
        ),
        "project_drill": [
            {
                "q": "app/coach/content/extended.py's hr-question topic lists success in six months, code review, on-call and the hardest part. What do those four have in common?",
                "a": "They cannot be answered from the website, and each one changes whether you want the job: success tells you the expectation, review tells you how you grow, on-call tells you the real load, and the hardest part tells you the truth. The topic also says to avoid website-answered questions and salary in round one - the same ranking the sorter encodes.",
            },
            {
                "q": "company.py labels evidence VERIFIED, REPORTED and PREDICTED. How does that affect the questions you ask?",
                "a": "Do not ask what is already verified on the official site, and do not present reported material as fact. If you read a candidate report saying the process has three rounds, ask 'I read a report of three rounds - how does it actually work here?' rather than 'so your process is three rounds, right?'. The evidence policy is a politeness rule as much as an accuracy rule.",
            },
            {
                "q": "company.py's _process_sentences extracts statements about interview rounds from official pages. Why might 'What is your interview process?' be a weak question?",
                "a": "Because it is often already published and already extracted - the research engine treats it as VERIFIED when it comes from the company's own domain. Asking it spends your slot on something you could have read. Ask about the work instead, or ask a second-order question: 'How much of the process is pair programming vs take-home?' That is not on the website and it tells you something real.",
            },
            {
                "q": "projects.py's proj-tell-me-about-yourself has followups 'Which project are you most proud of?' and 'Why Generative AI?'. What makes those good follow-ups, and what does that teach your questions?",
                "a": "They are specific and open: they name a concrete area and invite a story rather than a yes/no. Your questions should do the same - 'How does the team review code?' not 'Is code review good?'. The interviewer's followups come from the reference question's followups list; yours should come from real uncertainty about the work.",
            },
            {
                "q": "interviewer.py's answer_payload returns both the evaluated followup and the reference row's model_followups. Why does that matter for your questions?",
                "a": "Because the interviewer already has prepared followups - the session is content-driven, not improvised. Your questions are the mirror of that: prepared, specific and connected to what was said. If you ask something the interviewer already planned to answer, you get a generic reply; if you ask about a detail from their last answer, you get the real conversation.",
            },
        ],
        "exercise": (
            "Run the sorter. Add 'What does the team's on-call week look like?' and 'How many "
            "employees do you have?' and explain the two placements. Then write one question "
            "that the website cannot answer."
        ),
        "common_errors": [
            "'Any question is better than none.'",
            "Asking about salary in the first round.",
            "Asking what the website already answers.",
            "Ten questions with no listening.",
            "A question that is really a humble-brag.",
            "Not following up on an answer.",
        ],
        "modifications": [
            "Add a stage (first round / final / offer) and make the weights depend on it.",
            "Print the reason for each weight.",
            "Add a follow-up generator: given an answer, suggest one deeper question.",
        ],
        "challenge": (
            "Pick three companies you are applying to, prepare five questions each from their JD "
            "and research, and check after each interview which questions actually produced new "
            "information. Keep the winners."
        ),
        "interview": [
            {"q": "Do you have any questions for us?", "company": "Infosys", "evidence": "COMMON PATTERN"},
            {"q": "What would you like to know about the team?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Is there anything you want to ask before we close?", "company": "TCS", "evidence": "COMMON PATTERN"},
        ],
    },
}
