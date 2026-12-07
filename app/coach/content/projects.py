"""Project and HR interview preparation.

Everything here is grounded in the candidate profile in
``config/profile.yaml``. Where a fact is unknown (metrics, team size,
salary), the content says so instead of inventing it.
"""

from __future__ import annotations

from typing import Any

from app.coach.content.python import Q, T


def topic(**kw: Any) -> dict[str, Any]:
    return T(**kw) | {"track": "projects"}


TOPICS: list[dict[str, Any]] = [
    topic(
        slug="proj-storytelling",
        title="Telling a project story",
        level="beginner",
        summary="Explain a project as problem → approach → implementation → result → limitation, with evidence.",
        explanation="Interviewers do not need a feature list; they need to see how you think. Start with "
        "the problem and who had it. Then the constraints, the architecture and the key decisions. "
        "Explain one difficult bug and how you diagnosed it. State what you measured or observed, and "
        "what you would improve. Use 'I' for your contribution and 'we' only when the work was shared. "
        "Never claim metrics you did not measure.",
        key_points=[
            "Problem and user first, technology second.",
            "One or two deep decisions beat ten shallow features.",
            "Name a real bug and the debugging method.",
            "End with a limitation and a concrete next step.",
        ],
        misconceptions=[
            "Reciting the tech stack as the whole answer.",
            "Claiming business impact that was never measured.",
            "Describing a tutorial project as production work.",
        ],
        expectations=[
            "Speak for 90 seconds, then invite questions.",
            "Be precise about what you personally built.",
        ],
        real_world=[
            "A fresher explaining a RAG project with chunking, retrieval and citation decisions.",
            "A Power BI project explained through the decision it supported.",
        ],
    ),
    topic(
        slug="proj-jolly-mady",
        title="Jolly Mady Knowledge AI",
        level="intermediate",
        summary="A knowledge platform that answers questions over personal and technical documents using RAG.",
        explanation="From the candidate profile: the project ingests documents, chunks and embeds them, "
        "retrieves relevant passages and answers with source-grounded responses through a chat interface. "
        "The defensible interview focus is the pipeline and the trade-offs: chunk size, embedding model, "
        "retrieval strategy, prompt grounding and evaluation. Do not claim user counts, accuracy numbers "
        "or production scale unless they were actually measured.",
        key_points=[
            "Ingestion → chunking → embeddings → vector search → grounded answer.",
            "Source grounding is the point of the project.",
            "Be ready to justify chunk size and top-k.",
            "State what is not measured (evaluation, scale).",
        ],
        misconceptions=[
            "Presenting it as fine-tuning.",
            "Claiming a retrieval accuracy figure that was never computed.",
            "Being unable to explain what happens when retrieval returns nothing relevant.",
        ],
        expectations=[
            "Draw the pipeline and explain each stage.",
            "Discuss one failure and how you would fix it.",
        ],
        real_world=[
            "Personal knowledge base for study notes and technical documents.",
            "A foundation for the RAG document Q&A project.",
        ],
    ),
    topic(
        slug="proj-rag-qa",
        title="RAG document question-answering system",
        level="intermediate",
        summary="Ask questions about PDFs and get answers grounded in retrieved passages.",
        explanation="The profile describes end-to-end ingestion, indexing and retrieval, with answers that "
        "cite the retrieved context. Strong interview answers cover PDF text extraction limits, chunk "
        "boundaries, embedding choice, similarity search, prompt design and refusal when context is "
        "insufficient. Be honest that PDF tables and scanned pages are hard, and describe how you would "
        "detect and handle them.",
        key_points=[
            "End-to-end pipeline, not just a prompt.",
            "Citations make answers checkable.",
            "Refusal is a required behaviour.",
            "PDF extraction quality bounds the system.",
        ],
        misconceptions=[
            "Saying the LLM searches the PDF directly.",
            "Ignoring scanned pages and tables.",
            "Claiming the system never hallucinates.",
        ],
        expectations=[
            "Explain retrieval and generation separately.",
            "Name a limitation and a mitigation.",
        ],
        real_world=[
            "Study material Q&A over lecture PDFs.",
            "Policy document Q&A with citations.",
        ],
    ),
    topic(
        slug="proj-powerbi",
        title="Power BI dashboards",
        level="beginner",
        summary="Two dashboards: hospital operations and mobile shop sales, built with Power BI, Excel and DAX.",
        explanation="The hospital dashboard covers admissions, occupancy and department performance with a "
        "star-schema model and DAX measures. The mobile shop dashboard covers revenue, product mix and "
        "trend analysis with filters for brand, model and period. Interviewers care about the data model, "
        "the measures and the decision each visual supports. Be ready to explain a star schema, why "
        "relationships matter and how you validated the numbers.",
        key_points=[
            "Fact table plus dimension tables.",
            "DAX measures vs calculated columns.",
            "Each visual should answer a question.",
            "Validate totals against the source.",
        ],
        misconceptions=[
            "Saying Power BI is just charts.",
            "Confusing calculated columns with measures.",
            "Ignoring data cleaning before modelling.",
        ],
        expectations=[
            "Explain the model and one DAX measure.",
            "Connect a visual to a decision.",
        ],
        real_world=[
            "Hospital occupancy trend for capacity planning.",
            "Brand and model mix for a retailer.",
        ],
    ),
    topic(
        slug="proj-data-analysis",
        title="Applied data analysis projects",
        level="beginner",
        summary="Exploratory analysis and classical ML exercises using Pandas, NumPy and scikit-learn.",
        explanation="The profile describes cleaning, feature preparation and model evaluation on public "
        "datasets, reported in notebooks. The interview risk is vagueness: 'I did EDA' is not an answer. "
        "Prepare one dataset, one question, one cleaning decision, one model and one honest result. "
        "Explain the baseline, the metric and why it was chosen.",
        key_points=[
            "One dataset, one question, one decision.",
            "Always compare against a baseline.",
            "Explain the metric choice.",
            "State the limitation of the result.",
        ],
        misconceptions=[
            "Reporting accuracy on an imbalanced dataset.",
            "Describing a tutorial as original work.",
            "Being unable to explain a preprocessing choice.",
        ],
        expectations=[
            "Walk through one analysis end to end.",
            "Interpret a result without overclaiming.",
        ],
        real_world=[
            "A churn or price prediction exercise with a baseline.",
            "An EDA that changed the modelling decision.",
        ],
    ),
    topic(
        slug="hr-tell-me-about-yourself",
        title="Tell me about yourself",
        level="beginner",
        summary="A 60–90 second professional story: who you are, what you trained in, what you built, what you want.",
        explanation="Structure: present (BCA graduate, MCA distance, Data Science and Generative AI training "
        "at PySpiders), proof (two RAG projects and two Power BI dashboards), and direction (first paid "
        "role in Data Science, AI/ML, Generative AI or Python development in Bengaluru or remote India). "
        "Do not recite a biography. Do not claim professional experience. End with why this role fits.",
        key_points=[
            "Present → proof → direction.",
            "60–90 seconds, then stop.",
            "Mention one project with a concrete detail.",
            "Be explicit that you are a fresher.",
        ],
        misconceptions=[
            "Starting from school and listing every year.",
            "Claiming years of professional experience.",
            "Giving a generic answer with no evidence.",
        ],
        expectations=[
            "Clear, specific and honest about fresher status.",
            "A natural invitation for follow-up questions.",
        ],
        real_world=[
            "Any HR or screening round.",
            "The first question in most Indian fresher interviews.",
        ],
    ),
    topic(
        slug="hr-strengths-weaknesses",
        title="Strengths, weaknesses and why hire you",
        level="beginner",
        summary="Give evidence-backed strengths and a real weakness with a concrete improvement plan.",
        explanation="A strength is credible only with an example: 'I debug systematically; when retrieval "
        "returned irrelevant chunks, I compared chunk sizes and added metadata filtering.' A weakness "
        "should be real but not disqualifying, followed by what you are doing about it. For 'why should we "
        "hire you', connect your training, projects and willingness to learn to the role's actual needs. "
        "Do not claim to have no weaknesses or to be perfect under pressure.",
        key_points=[
            "Strength + evidence.",
            "Real weakness + specific action.",
            "Match the role, not a generic pitch.",
            "Show learning velocity as a fresher.",
        ],
        misconceptions=[
            "Using a fake weakness such as 'I work too hard'.",
            "Listing strengths with no proof.",
            "Comparing yourself negatively to experienced candidates.",
        ],
        expectations=[
            "Self-awareness and honesty.",
            "A concrete improvement plan.",
        ],
        real_world=[
            "HR round and final manager round.",
            "Answering 'why should we hire a fresher?'",
        ],
    ),
    topic(
        slug="hr-salary-rejection",
        title="Salary expectations and handling rejection",
        level="beginner",
        summary="Research a range, be flexible, and treat rejection as feedback rather than a verdict.",
        explanation="For salary, avoid inventing a number. Say you are open and focused on the opportunity, "
        "then give a researched range for the role, city and fresher level if pressed. For rejection, ask "
        "for specific feedback, note what was missing, and turn it into a revision plan. Do not argue or "
        "send emotional replies. Keep a record so patterns become visible.",
        key_points=[
            "Research the market before the conversation.",
            "Give a range, not a single number.",
            "Ask for feedback after rejection.",
            "Convert feedback into a study task.",
        ],
        misconceptions=[
            "Refusing to discuss salary at all.",
            "Quoting a number with no research.",
            "Treating one rejection as proof of inability.",
        ],
        expectations=[
            "Professional, calm and specific.",
            "A learning loop after rejection.",
        ],
        real_world=[
            "Campus or fresher hiring discussions.",
            "Post-interview feedback emails.",
        ],
    ),
]


QUESTIONS: list[dict[str, Any]] = [
    Q(
        "proj-tell-me-about-yourself",
        "hr-tell-me-about-yourself",
        "Tell me about yourself.",
        "beginner",
        "I am a BCA graduate currently pursuing an MCA by distance. I trained in Data Science and "
        "Generative AI at PySpiders in Bengaluru from March to November 2026, where I built RAG "
        "applications and Power BI dashboards. I am now looking for my first paid role in Data Science, "
        "AI/ML, Generative AI or Python development.",
        "I am Madhavan, a BCA graduate and currently an MCA student in distance mode, which means I can "
        "work full-time. Over the last several months I completed hands-on training in Data Science and "
        "Generative AI at PySpiders in Bengaluru. My main work has been building retrieval-augmented "
        "applications: I built a document Q&A system and the Jolly Mady Knowledge AI platform, covering "
        "ingestion, chunking, embeddings, vector search and grounded answering. I also built two Power BI "
        "dashboards, one for hospital operations and one for mobile shop sales, so I am comfortable with "
        "SQL, data cleaning and reporting. I am a fresher and I am not pretending otherwise. What I can "
        "offer is a solid foundation, two end-to-end projects I can explain in depth, and a strong "
        "learning pace. I am looking for my first paid role in Bengaluru or remote within India where I "
        "can contribute to real AI or data work.",
        "The 90-second version should be a narrative, not a resume. Open with current identity and "
        "availability, then one proof point with technical depth, then direction. I would tailor the "
        "proof point to the role: for a GenAI role, lead with RAG and grounding; for a data role, lead "
        "with the Power BI model and SQL analysis. I would keep one honest limitation ready, such as "
        "'I have not yet worked on a production system at scale', and pair it with how I am closing that "
        "gap. The interviewer's real question is 'can I put this person in front of a team and a "
        "deadline?', so I would end with availability, location flexibility and the specific kind of "
        "work I want.",
        "Clarity, honesty about fresher status, and whether the story connects to the role.",
        ["BCA", "MCA distance", "PySpiders", "RAG", "Power BI", "fresher", "Bengaluru", "available"],
        ["BCA", "fresher", "RAG"],
        ["years of experience", "expert", "I know everything"],
        [
            "Reciting education history without any project evidence.",
            "Hiding fresher status or inflating experience.",
        ],
        "60–90 seconds: identity → training → two projects → what you want. Then stop and let them ask.",
        ["Which project are you most proud of?", "Why Generative AI?"],
    ),
    Q(
        "proj-jolly-mady-walkthrough",
        "proj-jolly-mady",
        "Walk me through the Jolly Mady Knowledge AI project.",
        "intermediate",
        "It is a knowledge platform that answers questions over personal and technical documents. I built "
        "an ingestion pipeline that chunks and embeds documents, stores the vectors, retrieves relevant "
        "passages for a question, and generates an answer grounded in those passages with the sources shown.",
        "The project has two paths. On ingestion, documents are loaded, split into chunks, converted to "
        "embeddings and stored with metadata such as source and position. On query, the question is "
        "embedded with the same model, the top-k closest chunks are retrieved, and those chunks are placed "
        "in a prompt that instructs the model to answer only from the context and cite the sources. The "
        "chat interface keeps the interaction usable. The design decisions I would highlight are chunk "
        "size and overlap, the embedding model, and how many chunks to pass to the model. A larger k gives "
        "more context but adds noise and cost. I would also mention what I have not measured: I do not "
        "have a labelled retrieval benchmark for this project yet, so I cannot claim an accuracy number. "
        "The next improvement would be a small golden set and reranking.",
        "The interesting engineering is in failure analysis. If the answer is unsupported, the cause could "
        "be extraction, chunking, retrieval or generation, and each has a different fix. I would instrument "
        "the pipeline to log the retrieved chunk IDs and scores for each query, then inspect cases where "
        "the correct passage was absent from the top-k. If it was absent, I would test hybrid retrieval "
        "and a reranker; if it was present but the answer ignored it, I would tighten the prompt and add "
        "citation validation. Parent-child chunking addresses the tension between precise retrieval and "
        "sufficient context. Scaling would mean moving from a local index to a persistent vector store "
        "with metadata filters and incremental updates.",
        "Whether you can defend design choices and admit what is unmeasured.",
        ["ingestion", "chunking", "embeddings", "vector search", "top-k", "grounding", "citations", "limitation"],
        ["chunk", "embedding", "retrieval", "grounded"],
        ["it is 99% accurate", "the model knows my documents"],
        [
            "Describing it as a chatbot with no retrieval detail.",
            "Inventing metrics or user numbers.",
        ],
        "Query → embed → top-k chunks → prompt with context and citation instruction → grounded answer.",
        ["How did you choose chunk size?", "What happens when nothing relevant is retrieved?"],
        "project",
    ),
    Q(
        "proj-rag-citation",
        "proj-rag-qa",
        "How does your RAG system make sure the answer is actually based on the document?",
        "intermediate",
        "I instruct the model to answer only from the retrieved context, require it to cite the source "
        "chunks, and treat a missing answer as a valid outcome. In a stronger version I would verify that "
        "each citation actually supports the claim.",
        "The first control is the prompt: the context is delimited, the instruction says to use only "
        "that context, and the model must return the source identifiers it used. The second control is "
        "behaviour on missing evidence: instead of guessing, it should say the documents do not contain "
        "the answer. The third is post-generation checking. At minimum I can verify that the cited chunk "
        "IDs exist and were actually retrieved. A stronger check is to compare each claim against its "
        "cited passage, either with an entailment model or a second judge, and flag unsupported claims. "
        "I would test this with questions whose answers are not in the corpus, because those reveal "
        "whether the model fabricates.",
        "Grounding is necessary but not sufficient. A model can cite a chunk that does not support the "
        "claim, which is why citation validity and claim-level faithfulness are separate checks. "
        "Retrieval quality bounds the whole system: if the right passage is not in the top-k, the honest "
        "outcome is refusal. Temperature reduction improves consistency, not truth. For evaluation I "
        "would build a labelled set with answerable and unanswerable questions, measure retrieval recall "
        "and faithfulness, and calibrate any LLM judge against human labels. No automated check is "
        "perfect, so high-stakes answers need review.",
        "Whether you distinguish citation presence from actual support.",
        ["grounding", "citation", "abstain", "faithfulness", "unanswerable", "evaluation"],
        ["context", "citation", "abstain"],
        ["the LLM is always truthful", "temperature 0 solves it"],
        [
            "Saying the model is instructed not to hallucinate, so it does not.",
            "Ignoring what happens when retrieval fails.",
        ],
        "Prompt requires [source_id] after each claim; a checker verifies the ID exists and the passage supports it.",
        ["How would you test an unanswerable question?", "What is faithfulness?"],
        "project",
    ),
    Q(
        "proj-hardest-bug",
        "proj-storytelling",
        "Describe the hardest bug you faced in a project and how you debugged it.",
        "intermediate",
        "I would pick one real bug, state the symptom, the hypotheses, the diagnostic steps and the fix. "
        "The structure matters more than the bug being dramatic, because it shows a debugging method.",
        "A strong answer follows: symptom → impact → hypotheses → evidence → fix → prevention. For "
        "example, in a RAG pipeline the symptom might be irrelevant answers for a specific document. My "
        "first hypothesis would be retrieval, so I would log the question, the retrieved chunk IDs and "
        "scores. If the right passage is missing, the bug is in ingestion or chunking, not generation. I "
        "would inspect the extracted text and chunk boundaries and find, for instance, that a table was "
        "split into meaningless rows. The fix is structure-aware extraction and larger parent chunks, and "
        "the prevention is a regression question in the evaluation set. I would be explicit that this is "
        "the method I used and what I actually observed.",
        "The interviewer is testing whether you can form and falsify hypotheses rather than change code "
        "randomly. Good debugging is observability: log inputs and intermediate outputs, reproduce with "
        "the smallest case, and change one variable at a time. In ML and RAG systems the bug is often in "
        "data or evaluation, not in the model call. Prevention means turning the diagnosis into a test. I "
        "would also mention the emotional discipline: stop, write down what is known, and avoid multiple "
        "simultaneous changes that make the result uninterpretable.",
        "Whether you have a repeatable debugging method and can admit uncertainty.",
        ["symptom", "hypothesis", "logs", "reproduce", "fix", "prevention", "test"],
        ["symptom", "hypothesis", "fix"],
        ["I just changed things until it worked", "it was the model's fault"],
        [
            "Giving a vague story with no diagnostic steps.",
            "Claiming a bug you clearly did not understand.",
        ],
        "Log retrieved chunk IDs → notice missing passage → inspect extraction → fix table handling → add regression question.",
        ["How did you prevent it from happening again?", "What would you log next time?"],
        "project",
    ),
    Q(
        "proj-why-hire-you",
        "hr-strengths-weaknesses",
        "Why should we hire you as a fresher?",
        "beginner",
        "Because I have built end-to-end projects in the exact areas you are hiring for, I can explain the "
        "trade-offs honestly, and I learn quickly. I am also clear about what I still need to learn.",
        "I would answer with three specifics rather than a generic claim. First, relevant proof: I have "
        "built RAG applications covering ingestion, chunking, embeddings and grounded answering, and I "
        "have built Power BI dashboards with SQL and DAX. That means I can contribute to real work rather "
        "than only knowing definitions. Second, working style: I debug systematically and I document what "
        "I do, which matters for a team. Third, honesty and pace: I am a fresher, so I will need "
        "onboarding, but I have already shown I can learn a stack independently and ship a working "
        "project. I would close by connecting to the role's actual requirements from the job description, "
        "not by claiming to be experienced.",
        "A fresher cannot win on experience, so the argument must be evidence of capability and "
        "trajectory. Concrete artefacts — a working RAG pipeline, a dashboard, a documented debugging "
        "story — are stronger than adjectives. I would also address the risk directly: what I lack in "
        "production experience, I compensate for with fundamentals, curiosity and a short ramp-up, and I "
        "am comfortable asking for help. If the role needs something I have not used, I would name it and "
        "describe how I would learn it, rather than pretending.",
        "Whether you can sell evidence without exaggerating.",
        ["relevant projects", "end-to-end", "debugging", "learning", "honest", "role fit"],
        ["projects", "learning", "fresher"],
        ["I am the best", "I have years of experience"],
        [
            "Listing adjectives with no evidence.",
            "Avoiding the fresher question instead of addressing it.",
        ],
        "Three sentences: project proof, working style, honest gap plus plan. Then connect to their JD.",
        ["What is your biggest weakness?", "Why this company?"],
    ),
    Q(
        "proj-salary-expectation",
        "hr-salary-rejection",
        "What are your salary expectations?",
        "beginner",
        "I am open and focused on the opportunity, but I have researched the market for this role and city. "
        "For a fresher position I would expect a range consistent with that research, and I am flexible.",
        "I would not invent a number on the spot. I would say that my priority as a fresher is the role, "
        "the learning and the team, and that I have looked at typical fresher ranges for this kind of "
        "position in Bengaluru. If the interviewer wants a figure, I would give a range rather than a "
        "single number, and explain that it is based on the role scope and my projects. If the offer is "
        "below my research, I would ask about the overall package, learning budget and review cycle "
        "instead of negotiating aggressively. I would also confirm whether the role is full-time or an "
        "internship with conversion, because that changes the expectation.",
        "The mechanics: whoever names a number first anchors the negotiation, so it is reasonable to ask "
        "for the band the company has budgeted. As a fresher, flexibility and total compensation matter, "
        "but so does not undervaluing yourself. A researched range should be based on current local "
        "postings for the same role and experience level, not on a guess. I would separate fixed pay, "
        "variable pay and benefits. If pressed for a number, I would give a range with the lower bound "
        "being a figure I would genuinely accept. I would never fabricate competing offers.",
        "Whether you are prepared, professional and honest about your level.",
        ["range", "research", "flexible", "fresher", "total compensation"],
        ["range", "research"],
        ["I need 20 LPA", "I will take anything"],
        [
            "Refusing to discuss salary at all.",
            "Quoting a number with no basis.",
        ],
        "'I am open; could you share the band for this role?' Then a researched fresher range if pressed.",
        ["What if the offer is lower than expected?", "How do you value learning versus pay?"],
        "behavioral",
    ),
]
