"""Deep interview blueprints, batch Z.

Six hand-written topics from the blockchain, game_dev and embedded tracks:
consensus, smart contracts, the game loop, ECS, interrupts and the I2C/SPI/UART
bus family. ``deep_topics`` imports this module and merges ``DEEP_BLUEPRINTS``
into its registry, so this file imports nothing from the app and can be
verified on its own.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "bc-consensus": {
        "depth": "full",
        "intro": (
            "In one sentence: consensus is the rule that decides which block comes next when "
            "nobody is in charge - proof of work buys the right with compute, proof of stake with "
            "bonded capital. This topic covers the mechanism, the trade-offs, working code, a "
            "stalled-testnet debugging case and the follow-ups."
        ),
        "what": (
            "A consensus protocol turns many independent nodes into one agreed, ordered history. "
            "Each block commits to its parent, so agreeing on the head agrees on the whole chain. "
            "Proof of work makes proposing a block cost hash attempts; proof of stake gives "
            "validators a proposal chance proportional to bonded stake and penalises misbehaviour "
            "by slashing that stake."
        ),
        "why": (
            "Without consensus, two nodes can accept different blocks and users cannot tell which "
            "history is real. The two families make different trades: PoW converts electricity and "
            "hardware into security and has probabilistic finality; PoS converts locked capital and "
            "can certify finality explicitly, but adds slashing, validator entry/exit and "
            "checkpoint-recovery assumptions. Neither is strictly 'more secure by definition' - "
            "the question is what assumption you are willing to pay for."
        ),
        "where": [
            "Comparing energy use between a PoW and a PoS network",
            "Understanding a validator bond and the slashing risk behind it",
            "Deciding how many confirmations to wait for before treating a payment as settled",
            "Explaining why a chain reorg happened after a partition",
        ],
        "how": [
            "Collect transactions and build a candidate block that references the parent hash.",
            "In PoW, vary a nonce until the block hash is below the difficulty target; the expected attempts are 16 per extra hex zero.",
            "Broadcast the block; other nodes validate the transactions, the parent and the proof before extending it.",
            "In PoS, a proposer is selected in each slot with probability proportional to its bonded stake; attestations from other validators vote on the head.",
            "When forks exist, the fork-choice rule picks the head: most cumulative work in PoW, a weighted attestation rule plus finality checkpoints in PoS.",
            "Slash validators whose signed messages conflict - equivocation or surround votes - which removes stake and eligibility.",
            "Finality: PoW blocks are only probabilistically settled with depth; PoS checkpoints can be marked final once enough stake attests.",
        ],
        "tradeoffs": [
            "Energy and hardware cost (PoW) vs locked capital and slashing risk (PoS).",
            "Probabilistic finality (PoW) vs explicit checkpoints that need a social recovery story after a catastrophic failure (PoS).",
            "Miner entry is permissionless but industrialised; PoS entry is a bond and a queue, which is cheaper but more concentrated by capital.",
            "PoW security is anchored outside the system (energy), PoS security is anchored inside it (stake) - which is why long-range attacks and weak subjectivity are discussed in PoS but not PoW.",
            "Short-term reorgs happen in both; only the cost of a deep reorg differs.",
            "Throughput is mostly a separate concern: consensus orders blocks, but block size and execution decide transactions per second.",
        ],
        "architecture": [
            "mempool: unconfirmed transactions",
            "block producer: miner (PoW) or selected proposer (PoS)",
            "validation: transactions, parent link, proof, state transition",
            "fork choice: cumulative work (PoW) or attestation weight + finality (PoS)",
            "finality: confirmations with exponential confidence (PoW) or checkpoints (PoS)",
            "economics: block reward, fees, slashing and the validator set",
        ],
        "worked_example": (
            "Mining 'block-42' with 2, 3 and 4 hex zeros took 274, 15,979 and 119,226 hashes in "
            "the demo, against expectations of 256, 4,096 and 65,536 - it is a geometric lottery, "
            "so one sample can be several times the expectation. The stake table turns "
            "{alice: 60, bob: 30, carol: 10} into 60% / 30% / 10% proposer chances. Halving bob's "
            "stake for equivocation drops the total bond from 100 to 85, so alice's share rises "
            "from 60% to about 70.6% without alice doing anything."
        ),
        "skeleton": r'''import hashlib

def mine(data, difficulty):
    # TODO: count hashes until the digest has `difficulty` leading zeros
    ...

stakes = {"alice": 60, "bob": 30, "carol": 10}
# TODO: print each validator's share of the total stake
# TODO: halve bob's stake for equivocation and print the new total
''',
        "implementation": r'''import hashlib


def mine(data, difficulty):
    # Count hashes until the digest has `difficulty` leading zeros.
    target = "0" * difficulty
    nonce = 0
    while not hashlib.sha256(f"{data}:{nonce}".encode()).hexdigest().startswith(target):
        nonce += 1
    return nonce + 1


print("proof of work: expected attempts are 16 ** difficulty")
for difficulty in (2, 3, 4):
    attempts = mine("block-42", difficulty)
    print(f"  difficulty {difficulty}: {attempts:6d} hashes (expected about {16 ** difficulty:5d})")

stakes = {"alice": 60, "bob": 30, "carol": 10}
total = sum(stakes.values())
print("\nproof of stake: chance to propose is stake / total")
for name, stake in stakes.items():
    print(f"  {name:5s} stake {stake:2d} -> {stake / total:.0%}")

slashed = dict(stakes)
slashed["bob"] //= 2
print("\nbob equivocated (two blocks at one height): slashed", stakes["bob"], "->", slashed["bob"])
print("total bonded stake:", sum(stakes.values()), "->", sum(slashed.values()))''',
        "line_notes": [
            "`target = \"0\" * difficulty` turns difficulty into a hash prefix; each extra hex zero multiplies expected attempts by 16.",
            "The loop hashes `data:nonce` and increments the nonce: that search is the whole of proof of work.",
            "`nonce + 1` counts attempts, not the final nonce value, because the nonce started at zero.",
            "Stake shares are probabilities, not guarantees - over many slots the proposer counts average out.",
            "`slashed[\"bob\"] //= 2` is a toy penalty; real slashing can remove a large fraction of the bond.",
            "Printing the total before and after shows that slashing concentrates proposing power in the remaining validators.",
        ],
        "expected_output": """proof of work: expected attempts are 16 ** difficulty
  difficulty 2:    274 hashes (expected about   256)
  difficulty 3:  15979 hashes (expected about  4096)
  difficulty 4: 119226 hashes (expected about 65536)

proof of stake: chance to propose is stake / total
  alice stake 60 -> 60%
  bob   stake 30 -> 30%
  carol stake 10 -> 10%

bob equivocated (two blocks at one height): slashed 30 -> 15
total bonded stake: 100 -> 85""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A small PoS testnet stops producing blocks for ten minutes while every validator "
            "reports 'healthy'. Diagnose in order: (1) the proposer schedule and the stake "
            "snapshot - a validator whose bond was slashed below the minimum silently stops "
            "being eligible; (2) the node's head against the finalised checkpoint - if the "
            "checkpoint is ahead, nodes are following different forks; (3) clock skew - slot "
            "assignment is time-based, so a node 30 seconds behind misses its slot. Do not "
            "restart every node at once; that destroys the evidence. Fix the bond or the clock, "
            "then watch one full slot round-trip."
        ),
        "followups": [
            {
                "q": "If proof of stake is cheaper, why does any chain still use proof of work?",
                "a": "Different security assumptions. PoW anchors security in hardware and energy outside the system and avoids weak subjectivity: a fresh node can verify the whole chain from genesis. PoS is cheaper and can finalise explicitly, but needs a checkpoint-recovery story and penalises misbehaviour with stake. Maturity, GPU ecosystems, regulation and ideology also keep PoW chains alive. The honest answer is that they trade energy, finality and recovery assumptions.",
            },
            {
                "q": "What stops a miner or staker from rewriting history?",
                "a": "In PoW, cumulative work: rewriting block N means redoing N and every block after it, faster than the honest network. In PoS, finality plus slashing: conflicting checkpoints can cost a large fraction of the bonded stake, and reverting a finalised one needs social recovery. Both allow shallow reorgs; only the cost of a deep one differs.",
            },
            {
                "q": "What is a 51% attack, and what can it actually do?",
                "a": "It is control of a majority of the resource (hashpower, or enough stake with the caveats of fork-choice). It can censor transactions and reorg recent blocks to double-spend. It cannot forge signatures or steal coins. In PoS, attempting to revert finalised blocks is slashed, so the attack is economic rather than merely costly.",
            },
            {
                "q": "What is the nothing-at-stake problem?",
                "a": "On a fork, a staker could sign both branches at almost no cost, so they would. Slashing for equivocation makes signing both expensive, and fork-choice rules reward only the branch that finalises. PoW does not have the problem because each block costs real work regardless of how many chains exist.",
            },
            {
                "q": "How does finality differ between the two families?",
                "a": "PoW finality is probabilistic: each extra block makes a reorg exponentially more expensive, but no depth is mathematically absolute. PoS checkpoints can be explicitly final: once enough stake attests, reverting requires an economic catastrophe plus social coordination. That is why exchanges wait for different confirmation counts on different networks.",
            },
        ],
        "spoken_answer": (
            "Consensus is how independent nodes agree on the next block. Proof of work makes "
            "block production cost hash attempts, so the longest cumulative-work chain wins and "
            "security is paid in energy. Proof of stake selects proposers in proportion to "
            "bonded stake and slashes validators that equivocate, which is cheap to run and can "
            "finalise checkpoints explicitly. The trade-offs are energy versus capital, "
            "probabilistic versus explicit finality, and permissionless hardware versus a "
            "validator set with entry and exit rules. A 51% actor can censor and reorg shallow "
            "history but cannot forge signatures. I would choose based on the finality and "
            "recovery story the application needs, not on a slogan."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/mentor_code_cs.py, the `bc-consensus` lesson mines at difficulty 3 before printing the stake table. Why show both mechanisms in one lesson?",
                "a": "Because consensus asks one question - who proposes the next block - and the lesson answers it twice: `mine()` shows work as the lottery ticket, the stake table shows bonded stake as the ticket. app/coach/content/extended.py adds the part code cannot show: finality is probabilistic in PoW and explicit in PoS.",
            },
            {
                "q": "extended.py lists bc-fundamentals as the prerequisite of bc-consensus. Why does the hash-chain come first?",
                "a": "Consensus only decides which valid block extends the chain. You cannot compare competing chains before you understand that each block commits to the previous hash and that nodes validate the rules - exactly what bc-fundamentals teaches.",
            },
            {
                "q": "The mentor lesson prints digest[:12] but mines against `digest.startswith(target)`. What is the difference?",
                "a": "Mining checks the full digest prefix against the target; the print only truncates for readability. Truncating for display is harmless, but never compare truncated hashes for validity - that weakens the check.",
            },
            {
                "q": "Why divide each stake by the total instead of printing raw stake?",
                "a": "The raw number is a weight; the chance is the share. stake / total turns {60, 30, 10} into 60% / 30% / 10%, and it still works when the total changes after slashing.",
            },
        ],
        "exercise": (
            "Run it unchanged. Then set alice's stake to 30 and predict the proposer shares "
            "before running; check how the slashed total changes too."
        ),
        "common_errors": [
            "Treating proof of stake as automatically less secure instead of comparing assumptions.",
            "Confusing a longer chain with the most cumulative work when difficulty varies.",
            "Assuming a block is final because it has a few confirmations.",
            "Forgetting that slashing changes the validator set and therefore the proposer shares.",
            "Attributing throughput to consensus alone when block size and execution also decide it.",
        ],
        "modifications": [
            "Add a `fork_choice` that compares cumulative work across two chains and prints the winner.",
            "Make slashing proportional (bob loses 50%, carol 10%) and reprint the proposer shares.",
            "Simulate a 51% miner: give one actor more than half the work and show it can outrun the honest chain.",
        ],
        "challenge": (
            "Model two chains with different total work and a stake-based finality rule: write "
            "the fork-choice function that never reverts a finalised block, and show a case "
            "where the longest chain loses."
        ),
        "interview": [
            {"q": "Compare proof of work and proof of stake.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How does finality differ between PoW and PoS?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "What would you measure before choosing a consensus mechanism?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "bc-smart-contracts": {
        "depth": "full",
        "intro": (
            "In one sentence: a smart contract is a deterministic program whose code and state "
            "live at an address and that every node executes for the same result - paid for in "
            "gas. This topic covers execution, reversion, determinism, working code, a "
            "balance-mismatch debugging case and the follow-ups."
        ),
        "what": (
            "A contract is code deployed on chain plus persistent storage at an address. A "
            "transaction calls it with input data; every full node executes the same bytecode "
            "against the same state and must reach the same result. Execution is metered by gas, "
            "and a revert undoes the transaction's state changes."
        ),
        "why": (
            "Because every node re-executes the contract, the result must be deterministic and "
            "the cost must be bounded - otherwise one infinite loop would halt the network. Gas "
            "prices computation and storage, reverts protect the chain from partial state, and "
            "immutability makes the deployed behaviour a public commitment. Upgradeability is a "
            "design choice that buys fixes at the price of governance risk."
        ),
        "where": [
            "A token contract with balances and transfer events",
            "An escrow that releases funds on a condition",
            "An NFT mint with an allowlist",
            "A DAO treasury behind upgradeable logic",
        ],
        "how": [
            "Deploy: the bytecode is stored at an address; storage starts empty (or from the constructor).",
            "Call: a transaction carries sender, value, gas limit and calldata.",
            "Execute: nodes run the code deterministically; each opcode charges gas.",
            "Mutate or revert: storage writes persist on success; a revert rolls back every state change from the call.",
            "Emit: logs record events for off-chain consumers; the contract cannot read them back.",
            "Consume gas: out-of-gas aborts the call; the spent gas is paid to the validator either way.",
            "Upgrade (optional): a proxy delegates to an implementation address chosen by an admin.",
        ],
        "tradeoffs": [
            "Storage is the expensive resource; events are cheaper than state but unreadable on chain.",
            "Immutability gives users a strong guarantee but no bug fixes; upgradeability gives fixes but moves trust to the admin key.",
            "Determinism forbids network calls, clocks and randomness - oracles and commit-reveal replace them at extra trust cost.",
            "Gas limits bound execution but make loops over unbounded data a denial-of-service risk.",
            "More validation means safer state but more gas per call.",
            "Public code invites both audits and attackers: transparency is not the same as safety.",
        ],
        "architecture": [
            "address -> {code, storage, balance}",
            "transaction: sender, calldata, value, gas limit",
            "EVM-like execution: deterministic opcodes, gas meter, call stack",
            "revert: undo state, keep spent gas",
            "logs: append-only events for off-chain indexers",
            "proxy (optional): delegatecall to an implementation chosen by an admin",
        ],
        "worked_example": (
            "With 10 gas, the 30-token transfer costs 3 and succeeds, leaving 7; the 50-token "
            "transfer charges 3 first, then fails on balance, so 4 gas remains but no state "
            "changed: owner 70, asha 30, one event. Running the same sequence twice gives "
            "identical state - determinism. With 2 gas both transfers fail before touching "
            "state: the balance stays {owner: 100} and the gas counter drops to 0 on the first "
            "out-of-gas, as a real EVM consumes it."
        ),
        "skeleton": r'''class Token:
    def __init__(self, supply):
        self.balances = {"owner": supply}
        self.gas = 0

    def transfer(self, sender, recipient, amount):
        # TODO: charge gas, validate, mutate, emit
        ...

# TODO: run two transfers, snapshot before, roll back on failure
# TODO: run the same sequence twice and compare the states
''',
        "implementation": r'''class OutOfGas(Exception):
    pass


class Token:
    def __init__(self, supply):
        self.balances = {"owner": supply}
        self.events = []
        self.gas = 0

    def _charge(self, units):
        if units > self.gas:
            available, self.gas = self.gas, 0
            raise OutOfGas(f"needs {units} gas, has {available}")
        self.gas -= units

    def transfer(self, sender, recipient, amount):
        self._charge(3)
        if amount <= 0:
            raise ValueError("amount must be positive")
        if self.balances.get(sender, 0) < amount:
            raise ValueError("insufficient balance")
        self.balances[sender] -= amount
        self.balances[recipient] = self.balances.get(recipient, 0) + amount
        self.events.append(("Transfer", sender, recipient, amount))


def run(gas):
    token = Token(100)
    token.gas = gas
    for sender, recipient, amount in [("owner", "asha", 30), ("asha", "ravi", 50)]:
        snapshot = (dict(token.balances), list(token.events))
        try:
            token.transfer(sender, recipient, amount)
        except (OutOfGas, ValueError) as error:
            token.balances, token.events = snapshot
            print(f"  {sender}->{recipient} {amount}: reverted ({error})")
    return token


print("gas = 10:")
first = run(10)
print("  gas left:", first.gas)
print("  balances:", first.balances)
print("  events  :", first.events)

second = run(10)
print("same inputs, same state:", (first.balances, first.events) == (second.balances, second.events))

print("gas = 2:")
low = run(2)
print("  gas left:", low.gas)
print("  balances:", low.balances)''',
        "line_notes": [
            "`_charge` runs before every state change: gas is metered like a resource, and an out-of-gas call cannot continue.",
            "Validation happens before mutation, so a raised error leaves balances untouched.",
            "The event is appended after the balances change: state first, log second.",
            "`snapshot` copies the dict and the list; without the copies the rollback would alias the mutated objects.",
            "Gas is not restored on revert: the work was done even though the state change was undone.",
            "Running the same sequence twice and comparing states is the simplest determinism test.",
        ],
        "expected_output": """gas = 10:
  asha->ravi 50: reverted (insufficient balance)
  gas left: 4
  balances: {'owner': 70, 'asha': 30}
  events  : [('Transfer', 'owner', 'asha', 30)]
  asha->ravi 50: reverted (insufficient balance)
same inputs, same state: True
gas = 2:
  owner->asha 30: reverted (needs 3 gas, has 2)
  asha->ravi 50: reverted (needs 3 gas, has 0)
  gas left: 0
  balances: {'owner': 100}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A deployed token reverts every transfer with 'insufficient balance' even for "
            "holders who have a balance. Read the balance mapping through a node call - it is "
            "public - and compare it with the Transfer events: the events show credits the "
            "mapping lacks. Two causes fit that evidence: an outer transaction reverted after a "
            "successful inner transfer, or an upgrade changed the storage layout so balances are "
            "read from the wrong slot. Diagnose by replaying the transaction against the same "
            "block state and by checking the proxy's implementation address. Never patch by "
            "minting to affected users before the storage mismatch is understood."
        ),
        "followups": [
            {
                "q": "Why can't a contract call an ordinary API directly?",
                "a": "Because every node must compute the same result. A network call returns different data at different times and cannot be verified by re-execution. Oracles bring external data in through a transaction signed by an oracle account - which adds a trust assumption the contract must account for.",
            },
            {
                "q": "What is gas for, and what happens when it runs out?",
                "a": "Gas measures computation and storage, pays the validator for work and bounds execution so a loop cannot halt the chain. Out of gas aborts the call, reverts its state changes and consumes the gas - the work was done even though the result was discarded.",
            },
            {
                "q": "Why is upgradeability a governance risk?",
                "a": "A proxy's behaviour is controlled by whoever can change its implementation or admin key. Users are trusting that key and its process, not the immutable code they audited. Timelocks, multisigs and published upgrade procedures reduce - but do not remove - the risk.",
            },
            {
                "q": "How is a revert different from an exception in a normal program?",
                "a": "A revert undoes every state change of the transaction and returns the remaining gas; an ordinary exception may leave partial state unless the code cleans up. In the toy lesson the try/except restores the snapshot manually - the equivalent work a chain does for you.",
            },
            {
                "q": "Why emit events if they cost gas?",
                "a": "Logs are far cheaper than storage for off-chain consumers, and indexers can build history from them. The contract itself cannot read them back, so events are for observability, not logic. Anything the contract must read later belongs in storage.",
            },
        ],
        "spoken_answer": (
            "A smart contract is code plus storage at an address. A transaction calls it and "
            "every node executes the same bytecode against the same state, so execution must be "
            "deterministic and is metered by gas. Gas bounds the work and pays the validator; a "
            "revert undoes the state changes but not the gas spent. Events are cheaper-than-"
            "storage logs for off-chain consumers, while balances and other facts the contract "
            "must read live in storage. Determinism is why a contract cannot call an API - an "
            "oracle transaction brings data in instead. Upgradeability is a trade: fixes for "
            "governance risk. In a token, the checks-effects-interactions order is the first "
            "defence."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/mentor_code_cs.py, the `bc-smart-contracts` Token.transfer checks amount and balance before mutating balances. Why does that order matter?",
                "a": "That is checks-effects-interactions: validate first, then change state, then emit. If you mutate before raising, the caller sees a half-applied transfer. A real EVM revert would roll it back, but ordinary code has no implicit rollback.",
            },
            {
                "q": "The lesson appends a Transfer event after updating balances. Can the contract read those events back?",
                "a": "No. Events are logs for off-chain indexers and UIs; contract storage is the only state the code can read. That is why balances live in a dict and events are a separate list in the lesson.",
            },
            {
                "q": "extended.py says a contract is immutable unless designed for upgradeability. Why is that a governance risk?",
                "a": "A proxy's behaviour is held by whoever can change its implementation or admin key. Upgradeability trades code immutability for operational trust: the contract is only as safe as that key and the process around it.",
            },
            {
                "q": "The lesson catches ValueError and prints 'reverted'. What does that model from the EVM?",
                "a": "An EVM revert undoes the transaction's state changes and consumes the gas spent so far. The try/except restores the snapshot manually - it works because transfer validated before mutating - and the gas counter is deliberately not restored.",
            },
        ],
        "exercise": (
            "Run it. Then set gas to 7 and explain exactly which transfer succeeds and why the "
            "second one still fails on balance rather than on gas."
        ),
        "common_errors": [
            "Assuming a smart contract can fetch a URL directly.",
            "Mutating state before validating, so a failed call half-applies.",
            "Forgetting that a revert does not refund the gas already spent.",
            "Treating an upgradeable contract as immutable code.",
            "Looping over unbounded storage - one call can run out of gas for everyone.",
        ],
        "modifications": [
            "Add an allowance mapping and transferFrom with the same checks.",
            "Charge more gas for storing a new recipient than for updating an existing one, as the EVM does.",
            "Add an admin pause flag and discuss who can flip it and what they can stop.",
        ],
        "challenge": (
            "Write a minimal token with an escape hatch you would actually defend: a timelocked "
            "admin function, an event for every state change, and a test showing an unauthorised "
            "caller cannot upgrade it."
        ),
        "interview": [
            {"q": "Explain how a smart contract executes and what gas is.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How would you design an upgradeable contract safely?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "Why can't a contract call an external API?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "gd-loop": {
        "depth": "full",
        "intro": (
            "In one sentence: the game loop turns elapsed time into simulation updates and renders "
            "as often as the display allows - and mixing variable and fixed time incorrectly is "
            "what makes motion jitter or physics explode. This topic covers delta time, the "
            "accumulator, integration stability, working code, a lag-spike debugging case and the "
            "follow-ups."
        ),
        "what": (
            "A game loop repeats three jobs: read input, update the simulation and render. Frame "
            "time varies with hardware and load, so motion must be scaled by delta time to be "
            "frame-rate independent, while physics is usually stepped at a fixed dt so the same "
            "inputs give the same result. The accumulator decouples the two."
        ),
        "why": (
            "A bullet that moves 2 pixels per frame moves twice as fast at 120 FPS as at 60. "
            "Multiplying by delta time fixes simple motion, but integration and collision are only "
            "stable and reproducible for a bounded step: a 200 ms lag spike fed to a stiff spring "
            "diverges. Fixed steps plus rendering interpolation give smoothness, determinism and "
            "stability - at the cost of a little latency and bookkeeping."
        ),
        "where": [
            "Smooth movement at 30 and 144 FPS",
            "A physics bug after a lag spike or alt-tab",
            "Deterministic replays and lockstep netcode",
            "Mobile games that must survive garbage-collection pauses",
        ],
        "how": [
            "Measure the frame time (clamped) and add it to an accumulator.",
            "While the accumulator holds at least one fixed dt, run one update and subtract dt.",
            "Keep the remainder for the next frame instead of discarding it.",
            "Render every frame; optionally interpolate between the previous and current state using remainder / dt.",
            "Cap the updates per frame so a long pause cannot spiral.",
            "Simple kinematics can use the frame delta directly; collisions, springs and anything stiff should use the fixed step.",
        ],
        "tradeoffs": [
            "Fixed step is stable and reproducible but adds input latency and costs bookkeeping; variable step is immediate but step-size dependent.",
            "More updates per second means more fidelity and more CPU; fewer means cheaper but less accurate.",
            "Interpolation smooths rendering but displays a state slightly in the past.",
            "Clamping frame time prevents explosions after a pause but deliberately loses real time.",
            "A max-steps cap prevents the spiral of death but makes the simulation run slow under overload - a visible, honest failure.",
            "Determinism needs fixed dt plus deterministic ordering, not just the accumulator.",
        ],
        "architecture": [
            "platform: input events, display refresh",
            "clock: frame delta, clamped",
            "accumulator: leftover time -> zero or more fixed updates",
            "simulation: fixed-step update (physics, gameplay)",
            "renderer: draws the latest (or interpolated) state",
            "replay/net: input per tick, deterministic ordering",
        ],
        "worked_example": (
            "The frame list sums to 0.281 s: at dt = 1/60 that is 16 fixed updates with 0.0143 s "
            "carried. The simple move integrates to the same 16.860 px whether 0.281 s arrives in "
            "one frame or five. The stiff spring (k = 400, damping = 2) stays at x = 0.102 with "
            "fixed steps but swings to x = -6.244 when the 200 ms lag spike is integrated as one "
            "step - explicit Euler is unstable once h * omega exceeds about 2, and here "
            "h * omega = 0.2 * 20 = 4."
        ),
        "skeleton": r'''DT = 1 / 60
frames = [0.020, 0.012, 0.200, 0.033, 0.016]

def fixed_steps(frame_times, dt=DT):
    # TODO: accumulate, run while accumulator >= dt, return steps and leftover
    ...

def spring(frame_times, fixed):
    # TODO: integrate x and v with either one big step or fixed steps
    ...

print(fixed_steps(frames))
print(spring(frames, True), spring(frames, False))
''',
        "implementation": r'''DT = 1 / 60
frames = [0.020, 0.012, 0.200, 0.033, 0.016]


def fixed_steps(frame_times, dt=DT):
    accumulator = 0.0
    steps = 0
    for frame in frame_times:
        accumulator += frame
        while accumulator >= dt:
            steps += 1
            accumulator -= dt
    return steps, accumulator


steps, leftover = fixed_steps(frames)
print(f"fixed step: {steps} updates, leftover {leftover:.4f} s")


def move(frame_times, speed=60.0):
    x = 0.0
    for frame in frame_times:
        x += speed * frame
    return x


many, one = move(frames), move([sum(frames)])
print(f"distance: {many:.3f} in many frames, {one:.3f} in one frame, equal={abs(many - one) < 1e-9}")


def spring(frame_times, fixed):
    x, v = 1.0, 0.0
    stiffness, damping = 400.0, 2.0
    for frame in frame_times:
        steps = []
        if fixed:
            accumulator = frame
            while accumulator >= DT:
                steps.append(DT)
                accumulator -= DT
        else:
            steps.append(frame)
        for h in steps:
            v += (-stiffness * x - damping * v) * h
            x += v * h
    return x


print(f"spring, fixed step   : x = {spring(frames, True):10.3f}")
print(f"spring, variable step: x = {spring(frames, False):10.3f}")''',
        "line_notes": [
            "`DT = 1 / 60` is the simulation step; frame times are only arrival times.",
            "The inner `while` can run zero, one or many updates for a single frame.",
            "`accumulator -= dt` keeps the fractional remainder instead of resetting to zero.",
            "`move` is frame-rate independent because velocity is per second, so only the sum of frame times matters.",
            "The spring updates velocity first, then position (semi-implicit Euler); the order changes the result.",
            "The variable-step spring is not 'smoother' - it is numerically unstable for the same physical system.",
        ],
        "expected_output": """fixed step: 16 updates, leftover 0.0143 s
distance: 16.860 in many frames, 16.860 in one frame, equal=True
spring, fixed step   : x =      0.102
spring, variable step: x =     -6.244""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Players report jitter on a 144 Hz monitor and physics explosions after alt-tab. "
            "Instrument frame time and updates per frame: after the pause the update count spikes "
            "because the accumulator is huge, and then the spring overshoots. Fix in order: clamp "
            "the incoming frame time (for example 250 ms) before adding it, cap updates per frame, "
            "and carry the rest or drop it deliberately. For the jitter, render at display rate "
            "with interpolation between the last two fixed states instead of stepping once per "
            "render. Re-test at 30, 60 and 144 FPS with identical inputs."
        ),
        "followups": [
            {
                "q": "Why not just multiply everything by delta time?",
                "a": "Simple kinematics are fine that way, but numerical integration and collision stability depend on step size. Stiff springs, fast bullets and contact solvers need a bounded fixed step; a large variable step can tunnel or diverge. Use variable dt for cosmetic motion and fixed dt for simulation.",
            },
            {
                "q": "What is the spiral of death?",
                "a": "When processing one update takes longer than dt, the accumulator grows every frame and queues even more updates, so the game never catches up. Cap the updates per frame, keep the remainder, and accept that the simulation slows down under overload.",
            },
            {
                "q": "Where does interpolation fit?",
                "a": "After the fixed updates, alpha = accumulator / dt says how far the render time is between the previous and current states. Rendering a lerp between them gives smooth motion without touching the simulation step - at the cost of showing a state slightly in the past.",
            },
            {
                "q": "How do you make a replay deterministic?",
                "a": "Fixed dt, recorded input per tick, deterministic ordering (entity ids, iteration order) and no wall-clock or unseeded randomness inside the simulation. Float behaviour must also be consistent, which is why cross-platform replays are harder than same-binary ones.",
            },
            {
                "q": "What does the 0.0143 leftover actually mean?",
                "a": "It is real time not yet simulated: the accumulator carries it into the next frame so long-run simulation keeps pace. Dropping it every frame makes the game run slower than wall time; carrying it is what prevents drift.",
            },
        ],
        "spoken_answer": (
            "The game loop reads input, updates and renders. Frame time varies, so motion is "
            "scaled by delta time to be frame-rate independent - but physics wants a bounded, "
            "constant step, so I accumulate real time and run fixed updates while there is at "
            "least one dt, keeping the remainder. Rendering runs every frame, optionally "
            "interpolated with the remainder. This gives stability and reproducibility, and it "
            "is what makes replays possible. The two failure modes I would name are the spiral "
            "of death - cap updates per frame - and integrating a huge lag spike in one step, "
            "which is exactly what my spring demo does: fixed stays near 0.1, variable swings to "
            "-6.2."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/mentor_code_ui.py, the `gd-loop` lesson accumulates frame times and subtracts dt = 1/60. Why an accumulator instead of stepping once per frame?",
                "a": "Because frame time varies while physics wants a constant step. The accumulator converts leftover render time into a whole number of fixed updates, so simulation speed does not depend on FPS.",
            },
            {
                "q": "Why print the leftover accumulator?",
                "a": "It is real time not yet simulated. Carrying it into the next frame prevents drift; discarding it makes the simulation run slower than wall time. My lesson shows 0.0143 s left after 16 updates.",
            },
            {
                "q": "extended.py warns that higher FPS does not always mean a better simulation. What does that mean?",
                "a": "Rendering smoother does not make the integrator more accurate or stable. A large variable step can diverge while a lower but fixed step stays stable - my spring goes from x = 0.102 fixed to x = -6.244 variable on the same frame list.",
            },
            {
                "q": "What is the spiral of death, and where would it appear in this lesson?",
                "a": "If one update takes longer than dt, the while loop queues more updates each frame and never catches up. The fix is a max-steps cap plus interpolation; the lesson has no cap because it processes a finite list.",
            },
        ],
        "exercise": (
            "Run it. Then move the 0.200 spike to the first frame and compare the variable-step "
            "spring with the fixed-step one; explain why the fixed result barely changes."
        ),
        "common_errors": [
            "Assuming higher FPS always means a better simulation.",
            "Discarding the accumulator remainder and drifting behind real time.",
            "Feeding an unclamped lag spike into the integrator.",
            "Forgetting a max-steps cap and hitting the spiral of death.",
            "Interpolating the simulation state instead of only the rendered state.",
        ],
        "modifications": [
            "Add a max-steps cap and count how many frames hit it.",
            "Add interpolation alpha = accumulator / dt and print the rendered position.",
            "Replace semi-implicit Euler with explicit Euler and compare stability.",
        ],
        "challenge": (
            "Build a replay harness: record inputs per fixed tick, simulate twice and assert the "
            "final state is identical. Then introduce wall-clock delta and show the replay "
            "diverges."
        ),
        "interview": [
            {"q": "Why a fixed timestep for physics but a variable one for rendering?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "How do you debug jitter in a game loop?", "company": "Google", "evidence": "COMMON PATTERN"},
            {"q": "What is the spiral of death and how do you cap it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "gd-ecs": {
        "depth": "full",
        "intro": (
            "In one sentence: ECS replaces class hierarchies with composition - entities are ids, "
            "components are data and systems process queries over component sets. This topic "
            "covers the mechanism, the real performance story, working code, a despawn-during-"
            "iteration debugging case and the follow-ups."
        ),
        "what": (
            "An entity is a bare id. Components are plain data attached to an id (position, "
            "velocity, health). A system is a function that queries the ids that own a set of "
            "components and transforms them. There is no behaviour on the entity itself: adding a "
            "behaviour means adding a component or a system, not a subclass."
        ),
        "why": (
            "Deep inheritance hierarchies force you to decide what an object is at compile time, "
            "and every new combination (a flying enemy, a burning rock) becomes another class. "
            "Composition lets you assemble behaviour at runtime, keeps each system small and "
            "testable, and - in packed implementations - groups the same data contiguously for "
            "cache-friendly iteration. It is a design choice: small games can be clearer with "
            "plain objects."
        ),
        "where": [
            "A movement system that touches only entities with position and velocity",
            "Adding a health component without editing every class",
            "Spawn/despawn-heavy scenes such as bullet hells",
            "Simulation code shared between client and server",
        ],
        "how": [
            "Allocate an entity id and attach component data to it.",
            "Store components per type: name -> {entity: data} (or a packed array in a typed ECS).",
            "Query: intersect the entity sets of the requested components.",
            "Run one system per concern over the query result.",
            "Remove a component by deleting it from its store; destroy an entity by removing it from every store.",
            "Defer structural changes while iterating, or iterate a snapshot.",
            "Optionally group entities by component signature (archetypes) so queries scan contiguous memory.",
        ],
        "tradeoffs": [
            "Composition is flexible but indirection costs: data is spread across stores and lookups are hash-based in a naive implementation.",
            "Cache locality is real only with packed archetype storage - a Python dict-of-dicts does not get it.",
            "More entities are cheap; per-entity Python objects are not. Profile before believing the ECS will be faster.",
            "Systems as plain functions are easy to test but have no ordering guarantees unless you define one.",
            "Deferred destruction prevents iteration bugs but makes entity lifetime less immediate.",
            "For a ten-object game, classes are simpler; ECS earns its complexity at scale.",
        ],
        "architecture": [
            "entity id: an integer, nothing more",
            "component store: name -> {entity: data}",
            "query: intersection of entity sets",
            "systems: movement, damage, render - each a function over the world",
            "destroy queue (optional): deferred removal after the systems finish",
        ],
        "worked_example": (
            "Three entities: hero {position, velocity}, slime {position, velocity, health} and "
            "rock {position}. After one movement tick the hero is at (2, 1), the slime at (4, 5) "
            "and the rock unchanged at (9, 9), because the query requires both position and "
            "velocity. Two damage ticks reduce the slime's health from 2 to 0 and despawn it, "
            "leaving no entity with health - while the rock never matched a velocity query and the "
            "hero never matched a health query."
        ),
        "skeleton": r'''class World:
    def __init__(self):
        self.next_id = 1
        self.stores = {}

    def spawn(self, **components):
        # TODO: allocate an id, store each component
        ...

    def query(self, *names):
        # TODO: intersect the entity sets
        ...

world = World()
hero = world.spawn(position={"x": 0, "y": 0}, velocity={"dx": 2, "dy": 1})
# TODO: move every entity that has position and velocity
''',
        "implementation": r'''class World:
    def __init__(self):
        self.next_id = 1
        self.stores = {}

    def spawn(self, **components):
        entity = self.next_id
        self.next_id += 1
        for name, data in components.items():
            self.stores.setdefault(name, {})[entity] = dict(data)
        return entity

    def despawn(self, entity):
        for store in self.stores.values():
            store.pop(entity, None)

    def query(self, *names):
        matching = set(self.stores.get(names[0], {}))
        for name in names[1:]:
            matching &= set(self.stores.get(name, {}))
        return sorted(matching)


world = World()
hero = world.spawn(position={"x": 0, "y": 0}, velocity={"dx": 2, "dy": 1})
slime = world.spawn(position={"x": 5, "y": 5}, velocity={"dx": -1, "dy": 0}, health={"hp": 2})
rock = world.spawn(position={"x": 9, "y": 9})

print("behaviour comes from component sets:")
for entity in (hero, slime, rock):
    traits = [name for name in ("position", "velocity", "health") if entity in world.stores[name]]
    print(f"  entity {entity}: {traits}")


def movement_system(world):
    for entity in world.query("position", "velocity"):
        position = world.stores["position"][entity]
        velocity = world.stores["velocity"][entity]
        position["x"] += velocity["dx"]
        position["y"] += velocity["dy"]


movement_system(world)
print("positions after one tick:")
for entity in world.query("position"):
    print(f"  {entity}: {world.stores['position'][entity]}")


def damage_system(world, amount=1):
    for entity in world.query("health"):
        health = world.stores["health"][entity]
        health["hp"] -= amount
        if health["hp"] <= 0:
            world.despawn(entity)
            print(f"  entity {entity} destroyed")


print("damage:")
damage_system(world)
damage_system(world)
print("entities with health:", world.query("health"))
print("slime still positioned?", slime in world.query("position"))
print("rock has velocity?", rock in world.query("velocity"))
print("hero can take damage?", hero in world.query("health"))''',
        "line_notes": [
            "`stores` maps component name to {entity: data}; that is the whole world.",
            "`spawn` copies data with `dict(data)` so later mutation does not touch the caller's literal.",
            "`query` intersects entity sets, so component order does not change the result.",
            "`sorted` makes iteration deterministic - important for reproducible simulation.",
            "`despawn` removes the entity from every store; no tombstone is left behind.",
            "Systems are plain functions: movement and damage are independent and composable.",
        ],
        "expected_output": """behaviour comes from component sets:
  entity 1: ['position', 'velocity']
  entity 2: ['position', 'velocity', 'health']
  entity 3: ['position']
positions after one tick:
  1: {'x': 2, 'y': 1}
  2: {'x': 4, 'y': 5}
  3: {'x': 9, 'y': 9}
damage:
  entity 2 destroyed
entities with health: []
slime still positioned? False
rock has velocity? False
hero can take damage? False""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "An entity stops appearing in the health query but the renderer still draws it for a "
            "frame - or a system raises 'dictionary changed size during iteration' when it "
            "despawns inside a query loop. The cause is the same: mutating component stores while "
            "iterating them. Fix by iterating a snapshot (query already returns a list) or by "
            "queueing destroyed ids and processing them after all systems run. Then check that "
            "despawn removes the entity from every store, not just health - a half-despawned "
            "entity is a ghost that keeps moving. Add an assertion that a destroyed id appears in "
            "no store."
        ),
        "followups": [
            {
                "q": "What are the alternatives to ECS?",
                "a": "Classic OOP hierarchies, composition via plain objects, node trees like Godot's, and Unity-style MonoBehaviour components. ECS is one point on the spectrum: maximal data/behaviour separation. Small games often do better with simpler composition.",
            },
            {
                "q": "Why do systems not live in components?",
                "a": "Components are data; systems are behaviour. Keeping behaviour out of the data lets you reorder, disable, parallelise and test systems independently, and keeps components cheap to copy and store.",
            },
            {
                "q": "How do you handle entity destruction during iteration?",
                "a": "Never mutate the collection you iterate. Either iterate a snapshot - my query returns a sorted list - or push ids to a destroy queue and drain it after the systems. Deferred destruction is usually the safer default.",
            },
            {
                "q": "What is an archetype, and why does it help performance?",
                "a": "An archetype groups entities by their exact component signature, so each group's components are stored contiguously. A query then scans tightly packed arrays instead of doing hash lookups per entity - that is where the cache-locality claim becomes real.",
            },
            {
                "q": "When is ECS overkill?",
                "a": "When the game has a handful of objects and no performance pressure. The indirection costs clarity, and a plain class with a few methods is easier to read. Adopt ECS when you need runtime composition or you have measured iteration cost.",
            },
        ],
        "spoken_answer": (
            "ECS is composition over inheritance for game objects. Entities are ids, components "
            "are plain data attached to them, and systems are functions that query entities with "
            "the required components and transform them. This avoids deep hierarchies, makes "
            "behaviour assemble at runtime and keeps systems small and testable. The performance "
            "story - cache locality - is real only when components are stored in packed "
            "archetypes; my Python dict-of-dicts lesson shows the design, not the speed. The "
            "pitfalls are mutating stores while iterating and half-despawned entities. For a small "
            "game I would not bother."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/mentor_code_ui.py, the `gd-ecs` World stores components in defaultdict(dict). What does query('position', 'velocity') actually compute?",
                "a": "It intersects the entity sets of the two stores: an entity matches only if it has every requested component. The lesson then mutates position using velocity for exactly those entities.",
            },
            {
                "q": "The lesson's query returns a list, not a live view. Why does that matter for a damage system that despawns entities?",
                "a": "Iterating a snapshot means despawning mid-loop cannot skip the next entity or raise 'dictionary changed size'. My damage_system relies on that when it despawns the slime.",
            },
            {
                "q": "extended.py claims ECS improves cache locality. Does the Python lesson actually get that benefit?",
                "a": "No. Python dicts and objects are scattered in memory; the lesson demonstrates the compositional benefit, not the cache benefit. Archetype layouts in C++ or Rust are where locality is real.",
            },
            {
                "q": "Why is 'position' stored as data instead of a method on an Entity class?",
                "a": "Systems operate on data, and an entity can gain or lose a component at runtime without changing type. The lesson spawns a rock with only position and a slime with position, velocity and health from the same id space.",
            },
        ],
        "exercise": (
            "Run it. Then add a health component to the rock in spawn and see how the query "
            "results and the damage output change."
        ),
        "common_errors": [
            "Assuming ECS is required for every game.",
            "Mutating a component store while iterating it.",
            "Despawning from one store but leaving the entity in others.",
            "Expecting Python dict-based ECS to be faster than plain objects without measuring.",
            "Putting behaviour in components and then fighting the ordering.",
        ],
        "modifications": [
            "Add a render_system that draws only entities with a sprite component.",
            "Add component removal and a test that the entity disappears from queries.",
            "Implement an archetype index (signature -> entity set) and compare query cost.",
        ],
        "challenge": (
            "Add a spawn/despawn stress test with 10,000 entities and prove no entity survives in "
            "exactly one store after the destroy queue drains."
        ),
        "interview": [
            {"q": "When would you choose ECS over inheritance?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "What is cache locality and why does it matter in games?", "company": "Qualcomm", "evidence": "COMMON PATTERN"},
            {"q": "How do you profile and debug an ECS?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "emb-interrupts": {
        "depth": "full",
        "intro": (
            "In one sentence: an interrupt preempts the main loop, so the ISR must be short, shared "
            "state must be protected, and every event you want to keep needs somewhere to live. "
            "This topic covers the mechanism, latency and lost-update bugs, working code, a "
            "long-ISR debugging case and the follow-ups."
        ),
        "what": (
            "An interrupt is a hardware signal that suspends the current instruction stream and runs "
            "a handler (ISR) at a defined priority. The ISR should set a flag, push a byte or bump a "
            "counter, then return. The main loop (or a task) does the slow work. Latency, priority "
            "and the atomicity of shared state are the whole design space."
        ),
        "why": (
            "Polling wastes cycles and adds latency; interrupts let the CPU react immediately to a "
            "button, a UART byte or a timer. But the same preemption that makes them fast makes them "
            "dangerous: a long ISR blocks other interrupts, and a read-modify-write shared with the "
            "main loop can lose updates. Getting those two things right is the difference between "
            "a responsive device and a flaky one."
        ),
        "where": [
            "A button ISR that sets a flag",
            "A UART receive buffer",
            "A timer tick driving a control loop",
            "Wake-up from deep sleep on an external pin",
        ],
        "how": [
            "A peripheral raises an interrupt request line.",
            "The controller compares priorities and, if allowed, saves context and jumps to the vector.",
            "The ISR acknowledges the peripheral (clears the pending flag), reads or writes the data register, sets a flag or queues data.",
            "The ISR returns; the saved context resumes - or a higher-priority handler runs first.",
            "The main loop or an RTOS task consumes the flag or queue and does the slow work.",
            "Shared read-modify-write state is wrapped in a critical section (interrupts disabled) or replaced with an atomic.",
            "Measure the worst-case ISR duration and the latency of the most urgent source - they are the real budget.",
        ],
        "tradeoffs": [
            "Short ISRs keep latency low but push work and bookkeeping to the main loop; long ISRs are simpler but block everything at or below their priority.",
            "A bool flag is cheap but coalesces events; a counter or ring buffer keeps more history at the cost of memory and overflow handling.",
            "Disabling interrupts protects a critical section but adds latency to every source while it is off.",
            "Priority levels resolve contention but create inversion unless a locking protocol handles it.",
            "Volatile forces re-reads but is not atomicity; atomics are atomic but not free.",
            "Debouncing in the ISR avoids extra state in the main loop but keeps the ISR long.",
        ],
        "architecture": [
            "peripheral -> interrupt request -> controller -> vector table -> ISR",
            "ISR: clear pending, move data, set flag/counter/queue, return",
            "main loop or RTOS task: consume flag/queue, do the slow work",
            "critical section: disable interrupts around a shared read-modify-write",
            "measurement: GPIO pulse at ISR entry/exit, scope the width",
        ],
        "worked_example": (
            "The race example performs two increments but ends at count = 1: the main loop read 0, "
            "the ISR wrote 1, and the main loop wrote back 0 + 1. The critical-section version ends "
            "at 2. Three ticks arriving while a bool flag is set are serviced once; a counter "
            "services all three. With a 1 ms button deadline, an 8 ms UART ISR or a 12.5 ms flash "
            "ISR makes the button miss - only the 0.1 ms GPIO toggle fits."
        ),
        "skeleton": r'''class Controller:
    def __init__(self):
        self.count = 0
        self.interrupts_enabled = True

    def isr(self):
        # TODO: increment only when interrupts are enabled
        ...

    def main_race(self):
        # TODO: read, get preempted, write back
        ...

    def main_critical(self):
        # TODO: disable interrupts, increment, re-enable
        ...
''',
        "implementation": r'''class Controller:
    def __init__(self):
        self.count = 0
        self.interrupts_enabled = True
        self.log = []

    def isr(self):
        if not self.interrupts_enabled:
            self.log.append("isr deferred")
            return
        self.log.append("isr")
        self.count += 1

    def main_race(self):
        value = self.count
        self.isr()
        self.count = value + 1

    def main_critical(self):
        self.interrupts_enabled = False
        self.count += 1
        self.interrupts_enabled = True


race = Controller()
race.main_race()
print("race: 2 increments, count =", race.count, "| log:", race.log)

safe = Controller()
safe.main_critical()
safe.isr()
print("safe: 2 increments, count =", safe.count, "| log:", safe.log)

ticks = 3
flag = False
for _ in range(ticks):
    flag = True
serviced = 0
while flag:
    flag = False
    serviced += 1
print(f"bool flag: {ticks} ticks arrived, {serviced} serviced")

pending = 0
for _ in range(ticks):
    pending += 1
serviced = 0
while pending:
    pending -= 1
    serviced += 1
print(f"counter  : {ticks} ticks arrived, {serviced} serviced")

deadline = 1.0
print("button latency behind a running ISR (same priority, no preemption):")
for name, isr_ms in [("gpio toggle", 0.1), ("uart parse", 8.0), ("flash write", 12.5)]:
    verdict = "MISS" if isr_ms > deadline else "ok"
    print(f"  {name:12s} ISR {isr_ms:5.1f} ms -> worst wait {isr_ms:5.1f} ms: {verdict}")''',
        "line_notes": [
            "`main_race` reads, gets preempted, then writes back a value computed from the stale read.",
            "`main_critical` models disabling interrupts around a read-modify-write.",
            "The ISR logs instead of running while interrupts are disabled: that is what the window does.",
            "The bool flag keeps one bit of history; the counter keeps all of it.",
            "The latency table uses the running ISR's duration as the worst wait: same priority means no preemption.",
            "A 1 ms deadline is plausible for a button; 8 ms of UART parsing blows it.",
        ],
        "expected_output": """race: 2 increments, count = 1 | log: ['isr']
safe: 2 increments, count = 2 | log: ['isr']
bool flag: 3 ticks arrived, 1 serviced
counter  : 3 ticks arrived, 3 serviced
button latency behind a running ISR (same priority, no preemption):
  gpio toggle  ISR   0.1 ms -> worst wait   0.1 ms: ok
  uart parse   ISR   8.0 ms -> worst wait   8.0 ms: MISS
  flash write  ISR  12.5 ms -> worst wait  12.5 ms: MISS""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A device randomly loses button presses and occasionally hangs. The ISR prints debug "
            "output over UART, so a long ISR delays new interrupts and the UART buffer overruns; "
            "meanwhile the main loop increments a shared counter without a critical section, so "
            "counts are lost. Diagnose with a GPIO toggle: set a pin at ISR entry and clear it at "
            "exit, then measure the pulse on a scope - milliseconds, not microseconds. Fix in "
            "order: remove the print, set a flag or push to a ring buffer, protect the counter, "
            "and write down a worst-case ISR budget you can measure."
        ),
        "followups": [
            {
                "q": "Why is `value = count; isr(); count = value + 1` a classic bug?",
                "a": "Read-modify-write is not atomic. The ISR can run between the read and the write, and the main loop then overwrites the ISR's update with a value based on the stale read. Both increments happened; only one survives.",
            },
            {
                "q": "Does `volatile` fix the lost update?",
                "a": "No. Volatile forces the variable to be re-read from memory rather than cached in a register, but the read, the add and the store are still separate instructions. You need a critical section or an atomic operation.",
            },
            {
                "q": "How long is too long for an ISR?",
                "a": "A common rule of thumb is tens of microseconds, and always well under the shortest interrupt period you must serve. If you cannot measure it, you cannot claim it: toggle a pin and scope it. Anything longer should be deferred to a task or a queue.",
            },
            {
                "q": "What is priority inversion?",
                "a": "A high-priority task waits on a lock held by a low-priority task, and a medium-priority task preempts the low one, so the high task waits behind the medium one. Priority inheritance (the lock holder temporarily inherits the waiter's priority) bounds the delay; an RTOS mutex usually offers it.",
            },
            {
                "q": "Why doesn't a bool flag track every event?",
                "a": "It coalesces: N events arriving while the flag is set become one service call. If every event matters - UART bytes, timer ticks - use a counter or a ring buffer, and decide what happens on overflow instead of silently losing data.",
            },
        ],
        "spoken_answer": (
            "An interrupt preempts the main loop, so the ISR must be short: acknowledge the "
            "peripheral, move the data, set a flag or push to a queue, return. The main loop does "
            "the slow work. Two bugs bite everyone: a long ISR blocks all lower or equal "
            "priorities - measure it with a GPIO pulse - and a shared read-modify-write loses "
            "updates because the ISR can run between the read and the write; volatile does not "
            "fix that, a critical section or an atomic does. A bool flag also coalesces events, "
            "so use a counter or ring buffer when every event matters. I would measure worst-case "
            "ISR time and button latency before calling the design done."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/mentor_code_cs.py, the `emb-interrupts` InterruptController.trigger only appends to pending; service_next runs the handler later. Why model it that way?",
                "a": "It mirrors the rule that an ISR does the minimum - set a flag or push data - and returns. The main loop services the work, so a long handler does not block other interrupts.",
            },
            {
                "q": "service_next picks the pending source with the smallest priority number. What does that imply for a low-priority handler?",
                "a": "It waits until every higher-priority pending handler is served. If a high-priority handler is long, low-priority latency grows even though the ISR itself is short.",
            },
            {
                "q": "extended.py says shared state between ISR and main loop needs volatile or synchronisation. Why doesn't the Python lesson show a real race?",
                "a": "It is a single-threaded simulation: nothing preempts between two Python statements. My race example models the preemption explicitly; the fix is a critical section or an atomic operation, and volatile alone does not make read-modify-write atomic.",
            },
            {
                "q": "Why register handlers as lambdas returning strings instead of doing the work inline?",
                "a": "To keep the handler observable and short: the log records what ran, and the controller can order pending work by priority. It isolates scheduling from the work being scheduled.",
            },
        ],
        "exercise": (
            "Run it. Then change the bool-flag example to two ticks and explain the result; then "
            "give the serving loop a counter instead."
        ),
        "common_errors": [
            "Printing or blocking inside an ISR.",
            "Assuming volatile makes a shared counter safe.",
            "Using a bool flag when every event matters.",
            "Forgetting to acknowledge or clear the peripheral's pending flag.",
            "Holding interrupts disabled for longer than the most urgent latency budget.",
        ],
        "modifications": [
            "Give the controller preemption: a higher-priority trigger interrupts a lower handler, and count the nesting depth.",
            "Replace the bool flag with a ring buffer of size 4 and count overruns.",
            "Add priority inheritance to a mutex and compare the schedule with the naive one.",
        ],
        "challenge": (
            "Simulate a priority-inversion scenario with three handlers and a shared lock; measure "
            "the worst-case latency with and without priority inheritance."
        ),
        "interview": [
            {"q": "What belongs in an ISR?", "company": "Qualcomm", "evidence": "COMMON PATTERN"},
            {"q": "How do you share data between an ISR and the main loop?", "company": "Bosch", "evidence": "COMMON PATTERN"},
            {"q": "What is priority inversion and how do you bound it?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "emb-communication": {
        "depth": "full",
        "intro": (
            "In one sentence: UART is asynchronous and point-to-point, I2C is a slow addressed "
            "two-wire bus and SPI is a fast full-duplex shift register with chip selects - choose "
            "by speed, distance, pins and what the device speaks. This topic covers framing, "
            "addressing, bit order, working code, a dead-bus debugging case and the follow-ups."
        ),
        "what": (
            "Three digital buses for talking to peripherals. UART: two wires, no clock, start/data/"
            "parity/stop per byte. I2C: two open-drain wires (clock and data), 7-bit addresses, ACK "
            "per byte, multiple devices. SPI: clock plus MOSI/MISO and one chip select per device, "
            "MSB or LSB first, sending and receiving in the same clock cycles."
        ),
        "why": (
            "A sensor, a display and a flash chip rarely speak the same protocol. Choosing badly "
            "costs pins, throughput or reliability: I2C saves pins but is slow and shared, SPI is "
            "fast but needs a select line per device, UART is simple but point-to-point. And each "
            "bus has its own failure modes - parity and framing on UART, NACK and clock stretching "
            "on I2C, no acknowledgement at all on SPI."
        ),
        "where": [
            "A sensor over I2C",
            "An SD card over SPI",
            "A debug console over UART",
            "Choosing a bus for a new peripheral",
        ],
        "how": [
            "UART: agree on baud, framing (data bits, parity, stop) and bit order; each side samples the start bit and the following bit times.",
            "I2C: the master issues START, then address + read/write; the addressed device pulls SDA low for ACK; data bytes follow, each with an ACK/NACK; STOP ends.",
            "SPI: the master selects a device with its chip-select line, then clocks bits out on MOSI and in on MISO simultaneously; clock polarity and phase must match.",
            "Error handling: UART checks parity/framing, I2C checks ACK, SPI checks nothing - use CRC or a status register if the device supports it.",
            "Throughput: baud or clock divided by bits per byte (UART 8N1 = 10, I2C = 9 with ACK, SPI = 8), minus protocol gaps.",
            "Wiring: shared ground, matching voltage levels, pull-ups on I2C.",
        ],
        "tradeoffs": [
            "UART: simple, no addressing, point-to-point, only speed via baud; good over wires with matched ends.",
            "I2C: two pins for many devices, addressed and acknowledged, but slow (100 kHz-1 MHz typical), shared bandwidth and open-drain pull-ups.",
            "SPI: fastest, full duplex, no addressing overhead, but one pin per chip select, more wires and no ACK.",
            "Distance and noise: UART over a cable with a transceiver; I2C is short-board; SPI is shortest.",
            "Parity detects one-bit errors but not two; CRC is stronger and costs CPU.",
            "Software bit-banging is flexible but fails timing-critical modes; a hardware peripheral is the default.",
        ],
        "architecture": [
            "UART: TX/RX, baud generator, shift register, parity, RX buffer",
            "I2C: SCL/SDA open-drain with pull-ups, START/STOP, address + R/W, ACK bit, clock stretching",
            "SPI: SCLK, MOSI, MISO, CS per device, shift registers on both ends, CPOL/CPHA modes",
            "driver layer: device-specific registers over a bus primitive",
            "error path: parity/framing, NACK, CRC or status register",
        ],
        "worked_example": (
            "Decoding 'A' gives (65, True); flipping one data bit yields (81, False) because even "
            "parity no longer matches. Addresses 0x48 and 0x3C ACK on the toy I2C bus, 0x50 does "
            "not. SPI exchanges 0x42 out and 0x9A in during the same eight clocks. Theoretical "
            "throughput: UART 11,520 B/s (10 bits per byte at 115200), I2C 44,444 B/s (9 bits at "
            "400 kHz), SPI 1,000,000 B/s (8 bits at 8 MHz)."
        ),
        "skeleton": r'''def uart_frame(byte):
    # TODO: start bit, 8 data bits LSB first, even parity, stop bit
    ...

def uart_decode(frame):
    # TODO: rebuild the byte and check parity
    ...

devices = {0x48: "temperature sensor", 0x3C: "OLED"}
# TODO: print ACK or NACK for each address
# TODO: exchange one byte over SPI in both directions
''',
        "implementation": r'''def uart_frame(byte):
    data = [(byte >> bit) & 1 for bit in range(8)]
    parity = sum(data) % 2
    return [0] + data + [parity] + [1]


def uart_decode(frame):
    data = sum(bit << index for index, bit in enumerate(frame[1:9]))
    framed = frame[0] == 0 and frame[10] == 1
    return data, sum(frame[1:9]) % 2 == frame[9] and framed


frame = uart_frame(ord("A"))
print("UART frame :", frame)
print("UART decode:", uart_decode(frame))
broken = list(frame)
broken[5] ^= 1
print("bit flipped:", uart_decode(broken))

devices = {0x48: "temperature sensor", 0x3C: "OLED"}
print("I2C scan:")
for address in (0x48, 0x3C, 0x50):
    device = devices.get(address)
    print(f"  0x{address:02X}: {'ACK ' + device if device else 'NACK'}")


def spi_exchange(master, slave):
    mosi = [(master >> (7 - i)) & 1 for i in range(8)]
    miso = [(slave >> (7 - i)) & 1 for i in range(8)]
    received = sum(bit << (7 - i) for i, bit in enumerate(miso))
    return mosi, received


mosi, received = spi_exchange(0x42, 0x9A)
print("SPI MOSI bits:", mosi)
print(f"SPI sent 0x42, received 0x{received:02X} in the same 8 clocks")

print("theoretical throughput:")
for name, clock, bits_per_byte in [
    ("UART 115200 8N1", 115200, 10),
    ("I2C 400 kHz", 400_000, 9),
    ("SPI 8 MHz", 8_000_000, 8),
]:
    print(f"  {name:16s} {clock / bits_per_byte:10,.0f} bytes/s")''',
        "line_notes": [
            "LSB first is the UART convention; reversing the order decodes to a different byte.",
            "Even parity is `sum(data) % 2`; it detects any single-bit flip, but not two.",
            "Checking the start and stop bits matters: a shifted frame can still have valid parity by accident.",
            "`devices.get(address)` returning None is the NACK - the toy bus has no electrical simulation.",
            "SPI sends and receives in the same clock cycles: MOSI and MISO are two wires with one shift register each.",
            "The throughput table is clock divided by bits per byte; real protocols add gaps and overhead.",
        ],
        "expected_output": """UART frame : [0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 1]
UART decode: (65, True)
bit flipped: (81, False)
I2C scan:
  0x48: ACK temperature sensor
  0x3C: ACK OLED
  0x50: NACK
SPI MOSI bits: [0, 1, 0, 0, 0, 0, 1, 0]
SPI sent 0x42, received 0x9A in the same 8 clocks
theoretical throughput:
  UART 115200 8N1      11,520 bytes/s
  I2C 400 kHz          44,444 bytes/s
  SPI 8 MHz         1,000,000 bytes/s""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A new sensor works on the bench but returns 0xFF on the device. 0xFF is what a bus "
            "reads when nobody drives it - typically a pull-up with no device responding. Check "
            "in order: wiring and ground, voltage levels (a 3.3 V sensor on a 5 V bus or the "
            "reverse), then the address - scan the bus and confirm the device ACKs. On I2C a NACK "
            "after the address means wrong address or a stuck bus; on SPI wrong clock polarity/"
            "phase gives shifted bits (0x42 reads as 0x21); on UART swapped TX/RX means the frame "
            "never starts. Capture with a logic analyser before changing the driver."
        ),
        "followups": [
            {
                "q": "Why is UART point-to-point while I2C is a bus?",
                "a": "UART has no addressing and no shared arbitration: two wires connect two endpoints (plus optional flow control). I2C defines addresses and open-drain arbitration so many devices share the same two wires. SPI is in between: a bus electrically, but each device needs its own chip select.",
            },
            {
                "q": "What do error signals look like on each bus?",
                "a": "UART: parity, framing and overrun errors. I2C: NACK, arbitration lost, bus error and clock stretching. SPI: nothing built in - the master gets no acknowledgement, so devices expose status registers or you add a CRC.",
            },
            {
                "q": "Why can I2C clock stretching break naive drivers?",
                "a": "A slow slave can hold SCL low to pause the master. A driver that assumes it owns the clock keeps shifting and corrupts the transfer. The master must sample SCL and wait, and bit-banged drivers often do not.",
            },
            {
                "q": "When would you choose SPI over I2C?",
                "a": "When you need throughput, full duplex or low latency - displays, SD cards, flash. The price is more pins (clock, two data lines and one select per device) and no acknowledgement. I2C wins when pins are scarce and the device is slow.",
            },
            {
                "q": "What is the difference between baud rate and bit rate?",
                "a": "Baud is the symbol rate; for UART each symbol is one bit, so with 8N1 a byte costs 10 bit times and throughput is baud/10. I2C and SPI are clocked, so the clock is the bit rate and protocol overhead (ACK, addressing) reduces the payload rate.",
            },
        ],
        "spoken_answer": (
            "UART, I2C and SPI solve the same problem - moving bytes to a peripheral - with "
            "different trade-offs. UART is asynchronous and point-to-point: start bit, data bits, "
            "optional parity, stop bit, no addressing. I2C is a two-wire addressed bus with ACKs, "
            "pull-ups and clock stretching; it saves pins but is slow and shared. SPI is a "
            "full-duplex shift register with a dedicated select per device: fastest and simplest "
            "electrically, but more pins and no acknowledgement. I choose by speed, pin budget, "
            "distance and what the device supports, and I always check voltage levels and bit "
            "order first when something does not respond."
        ),
        "project_drill": [
            {
                "q": "In app/coach/content/mentor_code_cs.py, the `emb-communication` lesson sends UART data LSB first but SPI MSB first. Is that a rule?",
                "a": "UART conventionally sends the least significant bit first. SPI has no fixed convention - MSB first is common - but both ends must agree on bit order and clock polarity/phase or the bytes arrive reversed.",
            },
            {
                "q": "The I2C scan prints NACK for 0x50. What is happening electrically?",
                "a": "No device acknowledges that address: the master releases SDA for the ACK bit and nothing pulls it low. A real driver must treat NACK as 'stop' and not read data.",
            },
            {
                "q": "Why does a UART frame need start and stop bits if the byte already has 8 data bits?",
                "a": "UART is asynchronous - there is no clock wire - so the start bit synchronises the receiver and the stop bit returns the line to idle before the next frame. That is why 8N1 costs 10 bit times per byte.",
            },
            {
                "q": "Why is I2C slower than SPI despite using fewer pins?",
                "a": "I2C shares two open-drain wires with addressing, ACKs and clock stretching, while SPI uses dedicated push-pull clock/data lines and chip selects for full-duplex transfer. In the throughput table, 400 kHz I2C is about 44k B/s versus 1M B/s at 8 MHz SPI.",
            },
        ],
        "exercise": (
            "Run it. Then switch parity to odd in both the encoder and the decoder: confirm that "
            "'A' still round-trips and that the flipped bit is still rejected."
        ),
        "common_errors": [
            "Assuming all buses are interchangeable.",
            "Mismatched voltage levels or a missing common ground.",
            "Swapped TX/RX, or reversed bit order between two SPI devices.",
            "Ignoring a NACK and reading garbage anyway.",
            "Forgetting I2C pull-up resistors or adding too many devices for the bus capacitance.",
        ],
        "modifications": [
            "Add odd parity as an option and test both conventions.",
            "Add I2C clock stretching: a slow device holds the clock and the master must wait.",
            "Compute energy per byte for each bus from a datasheet current figure and compare.",
        ],
        "challenge": (
            "Design a protocol over UART for a sensor node: framing, a checksum, retries and a "
            "timeout. Justify each field against the physical limits of the bus."
        ),
        "interview": [
            {"q": "Choose a bus for a sensor 10 cm away versus a display at 2 m.", "company": "Qualcomm", "evidence": "COMMON PATTERN"},
            {"q": "What can go wrong on I2C and how do you debug it?", "company": "Bosch", "evidence": "COMMON PATTERN"},
            {"q": "How does UART framing work?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
