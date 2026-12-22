"""Deep-topic blueprints, batch BS: frontend layout, responsive design, iOS
lifecycle, mobile networking, communication and research.

Six full-depth entries from the frontend, mobile, speech/audio and
professional-skills tracks. Each follows the hand-written format in
``deep_topics``: the mechanism, real trade-offs, a runnable lesson with its
exact output, a debugging case, five answered follow-ups, a spoken answer and a
project drill grounded in this repository.

Nothing here imports the application at module import time; the aggregator
(``deep_topics``) imports this module, not the other way around.
"""

from __future__ import annotations

from typing import Any

DEEP_BLUEPRINTS: dict[str, dict[str, Any]] = {
    "fe-css-box-model": {
        "depth": "full",
        "intro": (
            "In one sentence: every element is four nested rings - content, padding, border, margin - "
            "and most mystery overflow bugs are a disagreement about which ring width measures. This "
            "lesson computes outer widths under both box models, packs cards into a fixed container until "
            "they no longer fit, and shows why vertical margins collapse between siblings but stop "
            "collapsing once the parent has padding."
        ),
        "what": (
            "The CSS box model says every rendered element generates a rectangular box with four edges: "
            "the content box (where text and children live), the padding box, the border box and the "
            "margin box. The width and height properties size the content box by default "
            "(box-sizing: content-box). With box-sizing: border-box they size the border box instead, so "
            "padding and border are subtracted from the content. Margins are always outside the declared "
            "size, and adjoining vertical margins of block boxes in normal flow can collapse to the "
            "larger of the two."
        ),
        "why": (
            "It explains bugs that look unrelated: a card wider than its container, a 100%-width input "
            "that overflows a padded panel, a grid that blows out because one cell holds a long URL, or "
            "a gap between stacked sections that is neither margin. Interviewers ask it because it "
            "separates people who memorised 'border-box is better' from people who can compute the used "
            "width and predict the layout. It is also the foundation of responsive layout: percentages, "
            "max-width, grid tracks and flex sizes all resolve inside this model."
        ),
        "where": [
            "Cards and panels that overflow their column by exactly the padding",
            "Form inputs at width: 100% inside a padded container",
            "Grid or flex items that refuse to shrink next to long URLs or code",
            "Sticky headers whose padding changes their height",
            "Buttons with inconsistent padding and border between browsers",
        ],
        "how": [
            "The browser generates a box for every element: content, then padding, border and margin around it.",
            "Under content-box, outer width = declared width + left/right padding + left/right border.",
            "Under border-box, outer width = declared width, and content = declared - padding - border.",
            "An auto-width block fills its containing block minus margins, border and padding, which is why auto-width elements rarely overflow.",
            "Percentages resolve against the containing block's content width - including vertical padding.",
            "Adjoining vertical margins collapse to the maximum; a parent's padding or border stops a child's margin escaping.",
            "Grid and flex items have an automatic minimum size (min-content), so a track can refuse to shrink unless it is minmax(0, 1fr) or the item sets min-width: 0.",
        ],
        "tradeoffs": [
            "content-box keeps the text area exactly as declared but makes the outer size depend on padding and border; border-box makes the outer size predictable but padding eats the content.",
            "A global * { box-sizing: border-box } is consistent but can surprise a third-party widget written for content-box.",
            "Fixed width is exact but overflows small screens; max-width adapts but gives up control above the cap.",
            "Padding is inside the background and click target; margin is outside and collapses - they are not interchangeable spacing.",
            "Percentage widths track the container; fr units share the leftover space after gaps - different maths, different results.",
            "overflow: hidden hides an overflow bug; fixing the width removes it, and hiding can clip focus rings and text.",
        ],
        "architecture": [
            "DOM -> box tree: block boxes, inline boxes, and anonymous boxes around bare text",
            "layout: block formatting contexts stack boxes; inline formatting contexts lay out lines",
            "each box resolves its width against its containing block, margins collapse, then positions are assigned",
            "paint draws background, border and content in that order",
            "devtools: the computed panel shows used values, the box overlay shows the four rings",
        ],
        "worked_example": (
            "A 100px card with 16px padding and a 1px border is 134px wide under content-box, so only two "
            "fit in a 320px row with an 8px gap (276px used); under border-box it is 100px and three fit "
            "(316px). The 100px border-box card has only 66px of content. Three stacked 40px boxes with "
            "margins of 20 and 12 give a 152px parent with no padding: the gaps collapse to 20 and 12 and "
            "the outer margins escape. With 10px of padding nothing escapes and the parent is 204px - "
            "larger than 152, not smaller. If margins simply added, the same stack would be 208px."
        ),
        "skeleton": """def outer_width(width, padding, border, box_sizing="content-box"):
    # TODO: border-box returns width; content-box adds padding and border
    ...

def how_many(container, width, padding, border, gap, box_sizing):
    # TODO: count cards that fit, including the gaps between them
    ...

def parent_height(boxes, parent_padding=0):
    # TODO: sum heights, collapse adjacent margins with max(),
    #       and let the first/last margin escape when there is no padding
    ...

# TODO: print both box models, the content area, and the two stacks
""",
        "implementation": """def outer_width(width, padding, border, box_sizing="content-box"):
    if box_sizing == "border-box":
        return width
    return width + 2 * padding + 2 * border


def content_width(declared, padding, border, box_sizing):
    if box_sizing == "border-box":
        return declared - 2 * padding - 2 * border
    return declared


def how_many(container, width, padding, border, gap, box_sizing):
    outer = outer_width(width, padding, border, box_sizing)
    count = 0
    while (count + 1) * outer + count * gap <= container:
        count += 1
    return count, outer


def parent_height(boxes, parent_padding=0, parent_border=0):
    # boxes: (height, margin_top, margin_bottom)
    inner = boxes[0][0]
    for (_, _, prev_bottom), (height, top, _) in zip(boxes, boxes[1:]):
        inner += max(prev_bottom, top) + height
    if parent_padding or parent_border:
        return parent_border * 2 + parent_padding * 2 + boxes[0][1] + inner + boxes[-1][2]
    return inner  # first and last child margins collapse out of the parent


for sizing in ("content-box", "border-box"):
    count, outer = how_many(320, 100, 16, 1, 8, sizing)
    print(f"{sizing:11} card={outer:3}px  in 320px: {count} cards ({count * outer + (count - 1) * 8}px used)")

print("content area of a 100px border-box card:", content_width(100, 16, 1, "border-box"), "px")
print("content area of a 100px content-box card:", content_width(100, 16, 1, "content-box"), "px")

boxes = [(40, 20, 20), (40, 12, 12), (40, 12, 12)]
print("parent height, no padding:", parent_height(boxes))
print("margins escaping above and below:", boxes[0][1], boxes[-1][2])
print("parent height, 10px padding:", parent_height(boxes, parent_padding=10))
print("height if margins simply added:", 20 + 40 + 20 + 12 + 40 + 12 + 12 + 40 + 12)""",
        "line_notes": [
            "outer_width is the whole lesson in one function: border-box returns the declared width, content-box adds the rings.",
            "how_many counts gaps only between cards - n cards need n-1 gaps, the classic off-by-one.",
            "The while loop stops at the first card that does not fit, so it reports what the row can hold, not what you wished.",
            "content_width shows the hidden cost of border-box: a 100px card with 16px padding has 66px for text.",
            "parent_height collapses each adjacent pair with max(), which is why 20 and 12 become 20.",
            "The padded branch counts the first and last margins inside the parent; without padding they escape and are not part of its height.",
            "The last line is the naive model - 208px - and the 56px difference from 152 is entirely collapsing.",
        ],
        "expected_output": """content-box card=134px  in 320px: 2 cards (276px used)
border-box  card=100px  in 320px: 3 cards (316px used)
content area of a 100px border-box card: 66 px
content area of a 100px content-box card: 100 px
parent height, no padding: 152
margins escaping above and below: 20 12
parent height, 10px padding: 204
height if margins simply added: 208""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A three-column card grid overflows its container only on some pages. Do not start by adding "
            "overflow: hidden. First inspect one card in devtools: read the computed width, padding, border "
            "and the parent's content width, and add `outline: 1px solid red` to see the real edge. The "
            "usual causes, cheapest first: a card with width: 100% plus padding under content-box (fix "
            "with border-box or max-width); a grid item whose min-content size is a long URL or a <pre> "
            "(fix with minmax(0, 1fr) or min-width: 0 plus overflow-wrap); a negative margin or a fixed "
            "width that no longer fits; a percentage padding resolving against the wrong containing "
            "block. Change one thing, re-measure the same page, and confirm the card still fits at 320px "
            "and at 200% zoom."
        ),
        "followups": [
            {
                "q": "Does box-sizing change margins?",
                "a": "No. It only decides whether the declared width includes padding and border. The margin is always outside the border box, and it always participates in margin collapsing. That is why border-box fixes a padding overflow but not a margin overflow.",
            },
            {
                "q": "Why can a width: 100% input still overflow its parent?",
                "a": "Because 100% resolves against the parent's content box, then the input's own padding and border are added under content-box. With border-box it fits the content box exactly - unless it also has a margin, or the parent is a grid/flex item whose automatic minimum size is larger than the track. Check the parent's padding, the input's margin, and the min-width rule in that order.",
            },
            {
                "q": "When do margins collapse - and when not?",
                "a": "Adjoining vertical margins of block-level boxes in normal flow collapse: sibling margins, parent and first/last child when the parent has no border, padding or inline content, and empty boxes. They do not collapse across padding or border, between flex or grid items, for floats or absolutely positioned boxes, for inline-block, or when a box establishes a block formatting context (for example with overflow other than visible). Horizontal margins never collapse.",
            },
            {
                "q": "Why do grid items often need minmax(0, 1fr)?",
                "a": "A grid track's 1fr looks like 'all the leftover space', but a grid item's automatic minimum size is min-content. A long unbreakable string - a URL, an id, a code token - makes min-content wide, so the track refuses to shrink and the grid overflows. minmax(0, 1fr), or min-width: 0 on the item, removes that floor; then the text needs overflow-wrap or overflow-x to stay inside.",
            },
            {
                "q": "Is border-box always the right default?",
                "a": "For application UI, almost always: you size components, and padding should not change the size you asked for. content-box is more natural when you are sizing a content area - a text column, a canvas, an image - and want padding outside it. Third-party widgets may assume either, so scope the reset if a library misbehaves rather than mixing models per element.",
            },
        ],
        "spoken_answer": (
            "Every element is content plus padding, border and margin. By default width sizes the content "
            "box, so a 100px card with 16px padding and a 1px border is 134px wide; with box-sizing: "
            "border-box it stays 100px and the content shrinks to 66. Margins sit outside and collapse "
            "vertically: stacked boxes with margins 20 and 12 have a 20px gap, and a parent without "
            "padding lets the first and last margins escape. In the lesson two content-box cards fit in "
            "320px but three border-box cards do, and a padded parent is 204px while the unpadded one is "
            "152. The practical rules are: set border-box globally, prefer max-width over width, and when "
            "a layout overflows, read the computed box before hiding it with overflow."
        ),
        "project_drill": [
            {
                "q": "app/api/static/style.css starts with * { box-sizing: border-box; }. What does that change for .wrap and .card, and why a global reset?",
                "a": "For .wrap it means max-width: 1240px includes the 24px padding, so the content is 1192px; for .card a declared width includes the 16px padding and 1px border. Without the reset, every component that sets a width and also has padding overflows by that padding. A global reset makes the model consistent instead of per-component and easy to forget; the cost is that a 100px button with 16px padding has 66px of content, which the lesson prints.",
            },
            {
                "q": ".wrap uses max-width: 1240px; margin: 0 auto; padding: 24px. Why not width: 1240px?",
                "a": "max-width shrinks below 1240 when the viewport is small, while a fixed width would overflow on a phone; margin: 0 auto centres it when there is room. Because of border-box the 24px padding is inside the 1240, so the content is 1192. Under content-box the same declaration would be 1288px wide and overflow a 1280px screen.",
            },
            {
                "q": "app/coach/static/coach.css uses grid-template-columns: minmax(0, 2fr) minmax(0, 1fr) for .split, while app/api/static/style.css uses 1.35fr 1fr for .cols. Why does the minmax(0, ...) matter?",
                "a": "A grid item's automatic minimum size is min-content. In a 1fr track, a long URL, id or unbreakable code token forces the track wider than its share and the grid overflows its container. minmax(0, 2fr) removes that floor so the track can shrink and the item can scroll or wrap instead. The 1.35fr version is fine only as long as its content can break; the two files are an honest A/B of the same hazard.",
            },
            {
                "q": ".kv is grid-template-columns: 130px 1fr and becomes 1fr at max-width: 640px. How is the label column a box-model decision?",
                "a": "The 130px label plus a 12px gap is taken out of the content width before the value column gets anything. At a 320px viewport the .wrap padding leaves 272px, so the value column would be 130px - half the screen - while long values wrap badly. The media query moves to one column so each value gets the full width. It is the same arithmetic as the card row: fixed rings first, remainder second.",
            },
            {
                "q": "Many elements (.topbar, .card) have padding and border but no explicit width. What decides their width?",
                "a": "For a block-level element, width: auto fills the containing block minus margins, border and padding, so the content shrinks to make room and nothing overflows - under either box model. The classic overflow is not auto width; it is an explicit width: 100% plus padding under content-box, or a grid/flex item with a min-content floor. That is why the lesson's bug is in the explicit-width branch, not in the full-width header.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set the gap to 20 and predict how many cards fit in each box "
            "model before running. Finally give the card a 2px border and decide which model still fits "
            "three."
        ),
        "common_errors": [
            "Believing width includes padding by default (it does not under content-box)",
            "Adding overflow: hidden to hide an overflow instead of finding its cause",
            "Forgetting that margin is outside the background and the click target",
            "Assuming vertical margins always add up",
            "Ignoring the automatic min-content size of grid and flex items",
            "Mixing box-sizing models across components and blaming the browser",
        ],
        "modifications": [
            "Switch only the card row to border-box and compare the counts with the global version.",
            "Replace the fixed 320px container with a max-width and print the counts at three widths.",
            "Add 10% horizontal padding and show that it resolves against the container width.",
            "Swap the two margin values (20 and 12) and confirm the collapsed gap does not change.",
        ],
        "challenge": (
            "Write a mini layout engine: given a container width, a gap and a list of cards with width, "
            "padding, border, margin and box-sizing, return each row's used width, flag overflow, and "
            "stack rows vertically with margin collapsing. Prove it with assertions for both box models "
            "and for a card whose border pushes it over the edge."
        ),
        "interview": [
            {"q": "Explain the CSS box model and what box-sizing changes.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does my 100%-width input overflow its parent?", "company": "Flipkart", "evidence": "COMMON PATTERN"},
            {"q": "When do vertical margins collapse?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "fe-responsive": {
        "depth": "full",
        "intro": (
            "In one sentence: responsive design is not one breakpoint per device - it is a layout that "
            "stays usable as the viewport, the zoom level, the input method and the user's preferences "
            "change. This lesson simulates an intrinsic card grid, mobile-first breakpoints, fluid type and "
            "navigation wrapping across five widths, then re-runs the same layout at 200% zoom."
        ),
        "what": (
            "Responsive design adapts a page to the environment: viewport width and height, orientation, "
            "pixel density, input method (touch, mouse, keyboard), user preferences (colour scheme, "
            "reduced motion, font size) and zoom. The tools are a correct viewport meta tag, fluid and "
            "intrinsic layout (percentages, fr, minmax, clamp), media queries for structural changes, and "
            "testing at the extremes rather than at device presets."
        ),
        "why": (
            "Phones are a primary way to read the dashboard, and a missing viewport meta makes every media "
            "query evaluate against a roughly 980px layout viewport, so the small-screen rules never fire "
            "and users must pinch-zoom. Breakpoint-per-device aged badly the moment tablets and foldables "
            "appeared. Zoom and keyboard access are accessibility requirements: WCAG reflow expects content "
            "to work at 320 CSS px, which is 400% zoom on a 1280px screen. Intrinsic layout handles widths "
            "you never enumerated."
        ),
        "where": [
            "A dashboard that must work on a phone, a laptop and a projector",
            "Navigation that wraps instead of overflowing",
            "Data tables that need a different shape on small screens",
            "Dark mode following the operating system",
            "Text and forms at 200% zoom or a larger browser default font",
        ],
        "how": [
            "Include <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"> and never disable zoom.",
            "Start from the narrowest layout (mobile-first) and add min-width queries as space appears.",
            "Prefer intrinsic tools first: %, fr, minmax, auto-fit, clamp, max-width - they respond continuously.",
            "Add a breakpoint where the layout actually breaks, not where a device happens to be.",
            "Convert fixed widths to max-width; give images max-width: 100% and height: auto.",
            "Test at 320px, at 200% and 400% zoom, with a keyboard only, with long content and in RTL.",
            "Treat preferences as part of the environment: prefers-color-scheme, prefers-reduced-motion, pointer: coarse.",
            "Reflow content on small screens instead of hiding it.",
        ],
        "tradeoffs": [
            "Mobile-first ships less override CSS and forces prioritisation; desktop-first matches a desktop-first product (this repo) but accumulates overrides.",
            "Breakpoints are predictable and easy to reason about; fluid layout is continuous but can produce awkward intermediate sizes.",
            "px type is exact; rem type respects the user's base font size - page zoom scales both, so test zoom either way.",
            "Hiding secondary content on mobile is easy and loses information; reflowing keeps everything and costs layout work.",
            "auto-fit minmax adapts without queries but item widths vary and a last row stretches; fixed columns are predictable but need queries.",
            "Large touch targets are accessible but reduce density on a small screen.",
        ],
        "architecture": [
            "semantic HTML and content first - the layout should be readable with CSS off",
            "intrinsic layout: grid and flex rules that work without any query",
            "breakpoints only for structural changes: a sidebar moving below, a table becoming cards",
            "enhancement layer: colour scheme, reduced motion, hover vs touch",
            "verification at the extremes: 320px, 200%/400% zoom, keyboard, long strings",
        ],
        "worked_example": (
            "With repeat(auto-fit, minmax(150px, 1fr)), a 320px viewport gives one 272px card; 375px gives "
            "two at 155.5px; 768px gives four at 168px; 1440px gives eight at 160px - the column count "
            "changes with no media query at all. The mobile-first layout rules give one column below 700, "
            "two from 700 and three from 1100. A 375px phone at 200% zoom behaves like 187.5 CSS px: font "
            "14, one column, nav two per row over five rows. A 1440px desktop at 200% zoom is 720 CSS px "
            "and still gets two layout columns - which is why testing a device is not the same as testing "
            "a width."
        ),
        "skeleton": """import math

def clamp(lo, preferred, hi):
    # TODO: return the middle value bounded by lo and hi
    ...

def auto_fit(container, min_item=150, gap=16, padding=24):
    # TODO: columns = how many min_item tracks fit with gaps
    # TODO: return columns and the resulting item width
    ...

def layout_columns(viewport):
    # TODO: apply mobile-first rules [(0, 1), (700, 2), (1100, 3)]
    ...

def nav_rows(viewport, links=9, item=64, gap=4, padding=12):
    # TODO: per-row count and wrapped row count
    ...

# TODO: print the table for 320, 375, 768, 1024, 1440
# TODO: repeat at 200% zoom (viewport / 2)
""",
        "implementation": """import math


def clamp(lo, preferred, hi):
    return max(lo, min(preferred, hi))


def fluid_font(viewport):
    return clamp(14, 8 + 0.025 * viewport, 20)


def auto_fit(container, min_item=150, gap=16, padding=24):
    available = container - 2 * padding
    columns = max(1, int((available + gap) // (min_item + gap)))
    return columns, (available - (columns - 1) * gap) / columns


def layout_columns(viewport):
    # mobile-first: every matching min-width rule applies, the last one wins
    rules = [(0, 1), (700, 2), (1100, 3)]
    columns = 1
    for min_width, value in rules:
        if viewport >= min_width:
            columns = value
    return columns


def nav_rows(viewport, links=9, item=64, gap=4, padding=12):
    available = viewport - 2 * padding
    per_row = max(1, int((available + gap) // (item + gap)))
    return per_row, math.ceil(links / per_row)


print(f"{'viewport':>8} {'cards':>5} {'card px':>7} {'font':>5} {'layout':>6} {'nav':>7}")
for width in (320, 375, 768, 1024, 1440):
    columns, item = auto_fit(width)
    per_row, rows = nav_rows(width)
    print(
        f"{width:>8} {columns:>5} {item:>7.1f} {fluid_font(width):>5.1f} "
        f"{layout_columns(width):>6} {per_row}x{rows:>4}"
    )

print()
for label, viewport in (("375px phone at 200% zoom", 187.5), ("1440px desktop at 200% zoom", 720)):
    per_row, rows = nav_rows(viewport)
    print(f"{label} = {viewport} CSS px:")
    print(f"  font {fluid_font(viewport):.1f}, layout {layout_columns(viewport)} column(s), nav {per_row} per row ({rows} row{'s' if rows != 1 else ''})")""",
        "line_notes": [
            "clamp is the whole fluid-type idea: a floor for small screens, a slope tied to the viewport, a ceiling for large ones.",
            "fluid_font hits its 20px ceiling at 480px, so most of the table shows the maximum - a reminder that a steep slope is not always useful.",
            "auto_fit derives the column count from the available width, so it needs no breakpoints and no device list.",
            "The item width can go down when a new column appears (168 at 768 vs 155.5 at 375) - more columns is not monotonically wider items.",
            "layout_columns applies rules in ascending order so the last matching min-width wins: that is mobile-first.",
            "nav_rows counts gaps only between items, and ceil gives the wrapped rows.",
            "The zoom loop is the important one: 200% zoom halves the CSS viewport, so a desktop exercises phone breakpoints.",
        ],
        "expected_output": """viewport cards card px  font layout     nav
     320     1   272.0  16.0      1 4x   3
     375     2   155.5  17.4      1 5x   2
     768     4   168.0  20.0      2 11x   1
    1024     5   182.4  20.0      2 14x   1
    1440     8   160.0  20.0      3 20x   1

375px phone at 200% zoom = 187.5 CSS px:
  font 14.0, layout 1 column(s), nav 2 per row (5 rows)
1440px desktop at 200% zoom = 720 CSS px:
  font 20.0, layout 2 column(s), nav 10 per row (1 row)""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A layout looks fine in the browser's device toolbar but breaks on a real phone: text is tiny "
            "and the page is zoomed out. Check the viewport meta first - without width=device-width the "
            "phone lays out at about 980px and scales the result down, so every media query sees 980. If "
            "the meta is correct, check for a fixed width or min-width on the body or a table, a "
            "non-wrapping long string forcing horizontal scroll, and a position: fixed element whose "
            "width ignores the scrollbar. Then reproduce at 320px in the responsive mode and at 200% "
            "zoom, and finally with the keyboard only: an element that is visually responsive but traps "
            "focus is still broken."
        ),
        "followups": [
            {
                "q": "Why is the viewport meta tag required?",
                "a": "Without it a mobile browser lays the page out in a wide virtual viewport (around 980px) and scales it down to the screen. Media queries evaluate against that virtual width, so a 375px phone never matches max-width: 640 and the small-screen CSS never runs. width=device-width makes the CSS viewport the device width; initial-scale=1 sets the initial zoom. Disabling zoom is an accessibility failure and is not needed for the layout to work.",
            },
            {
                "q": "Mobile-first or desktop-first?",
                "a": "Either works if it is consistent. Mobile-first puts the smallest layout in the base rules and adds complexity with min-width, which usually yields less CSS and forces you to decide what is essential. Desktop-first starts from the full layout and strips it with max-width, which suits a product whose main surface is the desktop - as this repo does. The real failure is mixing directions and relying on source order by accident.",
            },
            {
                "q": "Are px font sizes bad for accessibility?",
                "a": "Page zoom scales px, so 200% zoom works with px type. The user's browser base-font-size setting does not affect px, only rem and em - so a user who raises their default font size gets no benefit from px. Use rem for type when you can, and always test zoom; the layout must reflow, not just shrink.",
            },
            {
                "q": "Why not just hide the sidebar on mobile?",
                "a": "Hiding removes content and navigation, not just pixels: a user who needs the sidebar cannot get it. Reflow - moving it below the main column, or behind a disclosure that is reachable by keyboard - keeps everything available. Hiding is acceptable only for duplicated or purely decorative content, and even then it should be a deliberate decision.",
            },
            {
                "q": "What does prefers-color-scheme have to do with responsive design?",
                "a": "It is the same principle applied to a different environment variable: adapt to the user's setting instead of assuming yours. Colour scheme, reduced motion, contrast preferences and pointer type are all media features; a dark theme honours the operating system, and reduced motion honours a vestibular preference. In this repo the dark theme is a pure CSS-variable swap, so it costs one block of overrides, not duplicated rules.",
            },
        ],
        "spoken_answer": (
            "Responsive means the layout survives the environment, not just the phone. I start with the "
            "viewport meta and semantic HTML, use intrinsic layout first - percentages, fr, minmax, "
            "auto-fit, clamp - and add a media query only where the structure actually breaks. At 320px "
            "the card grid is one column; at 1440px it is eight, with no query, because the column count "
            "is derived from the available width. Breakpoints follow mobile-first min-width rules. Then I "
            "test the extremes: 320px, 200% and 400% zoom, keyboard only, long strings. The zoom test "
            "matters because 200% on a desktop halves the CSS viewport to 720px - it exercises phone "
            "breakpoints without a phone. Finally I treat colour scheme and reduced motion as part of "
            "responsive, because they are the user's environment too."
        ),
        "project_drill": [
            {
                "q": "app/api/templates/base.html includes the viewport meta. What breaks without it on a phone?",
                "a": "The phone lays out the page at roughly 980px and scales it to the screen, so every max-width query in app/api/static/style.css sees 980px: the 640px topbar rule never fires, text renders tiny and the user must pinch-zoom. Taps also need zoom because the CSS pixels are smaller than the physical ones. With width=device-width, the queries see the real width and the 640, 700, 760 and 980 rules do their job.",
            },
            {
                "q": "style.css uses max-width queries at 980, 760, 700 and 640 - desktop-first. Is that a problem?",
                "a": "It is a choice, not a bug: the dashboard is a desktop product first and each query strips layout as space disappears. The cost is that the base rules are the most complex and mobile users download and then override them; when two rules match, source order decides, so the 640 block must come last. A mobile-first rewrite would make the single-column layout the base and add columns with min-width, which is usually less CSS - but it is a rewrite, not a correctness fix.",
            },
            {
                "q": ".stats uses repeat(auto-fit, minmax(150px, 1fr)) with no media query. Why does that work across widths?",
                "a": "The track count is computed from available space: at a 1192px content width, floor((1192 + 16) / 166) = 7 columns; at 320px minus 48px of padding, one column. The grid responds continuously to the container rather than at chosen device widths, so there is nothing to keep in sync. The trade-off is that the item width varies (about 157px at one extreme, wider at others) and the last row stretches, which is fine for stat cards.",
            },
            {
                "q": "The dark theme is a prefers-color-scheme block that swaps CSS variables at the top of style.css. Why is that 'responsive' and why variables?",
                "a": "It adapts to the user's environment - the same idea as a width breakpoint, with the operating system as the viewport. Variables mean the swap is one block of values: every rule that uses var(--bg) or var(--ink) updates without being duplicated, so the light and dark themes cannot drift apart. The alternative, duplicating selectors inside the media query, is longer and easy to forget.",
            },
            {
                "q": "At 200% zoom on a 1440px desktop the CSS viewport is 720px. Which of the repo's queries fire, and what does that tell you about testing?",
                "a": "The 980 and 760 max-width blocks fire, and the 700 one does not (720 > 700). So zoom exercises the tablet layout, not the phone one, and it keeps fonts rendering large while the layout narrows - a different stress from a device emulator. It tells you that device presets are not enough: test a range of widths, test zoom separately, and test keyboard focus order, which zoom does not exercise at all.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then set min_item to 220 and predict the column counts at 320, 768 "
            "and 1440 before running. Finally change the fluid font slope from 0.025 to 0.06 and explain "
            "why the large screens do not change."
        ),
        "common_errors": [
            "Shipping without the viewport meta and blaming the CSS",
            "Disabling pinch zoom to make the layout 'fit'",
            "One breakpoint per device name instead of where the layout breaks",
            "Testing only in the device toolbar and never at 200% zoom",
            "Hiding content on small screens instead of reflowing it",
            "Forgetting long words, tables and code blocks when testing narrow widths",
        ],
        "modifications": [
            "Change the layout rules to [(0, 1), (500, 2), (900, 3), (1300, 4)] and compare the table.",
            "Set gap to 0 and see how many more nav items fit per row.",
            "Simulate 400% zoom and decide which layout you would actually ship at that width.",
            "Make the font slope negative and watch clamp hit its floor - a bug you can now explain.",
        ],
        "challenge": (
            "Write a function that, given a container width and a nav item width, finds the smallest set "
            "of breakpoints from a candidate list that never overflows the nav and switches the layout "
            "only when needed. Compare the number of rules with a device-preset list and explain the "
            "difference."
        ),
        "interview": [
            {"q": "How do you build a responsive layout that survives 200% zoom?", "company": "Flipkart", "evidence": "COMMON PATTERN"},
            {"q": "Mobile-first or desktop-first - and why?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
            {"q": "Media queries vs container queries: when do you use each?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
        ],
    },
    "mob-ios-lifecycle": {
        "depth": "full",
        "intro": (
            "In one sentence: on iOS the app, the scene and each view have separate lifetimes, the OS can "
            "background or kill the app while a view that started work is already gone, so state must be "
            "saved at the scene boundary and work cancelled at the view boundary. This lesson models the "
            "scene state machine and counts how many requests still reach the server with and without "
            "cancellation on disappear."
        ),
        "what": (
            "Lifecycle is who owns what, and for how long. The app is the process: launched, foregrounded, "
            "backgrounded, possibly terminated. A scene is one UI instance: on iPhone usually one, on iPad "
            "several; it moves between active, inactive and background. A view is a node in the view tree "
            "that appears and disappears many times as the user navigates. A task started by a view has "
            "the view's lifetime only if you tie it there - and on iOS the system may suspend everything "
            "when the app is not on screen."
        ),
        "why": (
            "Getting this wrong produces the classic mobile bugs: the same network call fires three times "
            "because onAppear runs on every return; a callback updates a view that is gone; a draft is "
            "lost because nothing saved when the app went to background; an upload is killed mid-flight. "
            "The OS is allowed to terminate a backgrounded app at any time, so any state that only lives "
            "in memory is already at risk. Interviewers ask this because it separates 'it works on my "
            "simulator' from 'it survives a phone call'."
        ),
        "where": [
            "A detail screen that re-fetches every time the user navigates back",
            "A draft form that must survive backgrounding and termination",
            "An upload that must not be cancelled when the user switches tabs",
            "A timer that should pause when the app is inactive",
            "State restoration after the system purges the app",
        ],
        "how": [
            "Model the scene as a state machine: active <-> inactive <-> background; interruptions go active -> inactive without reaching background.",
            "On entering background: save the draft, cancel work that must not continue, and finish only short critical work in a background task.",
            "On returning to active: refresh from the source of truth instead of trusting stale in-memory data.",
            "On view disappear: cancel tasks. SwiftUI's .task cancels automatically when the view disappears; a manual Task must be cancelled explicitly.",
            "Check Task.isCancelled inside long loops - cancellation is cooperative, not preemptive.",
            "Do not attach once-per-app work to onAppear; attach it to the scene or to a model keyed by the view's identity.",
            "Use @SceneStorage / @AppStorage for small restoration state and a database for real drafts.",
        ],
        "tradeoffs": [
            "Saving on every change is durable but costs writes and battery; saving on background is cheap but loses everything if the app is killed first.",
            "Cancelling on disappear keeps data fresh and saves bandwidth; letting requests finish avoids refetching but can update a dead view.",
            "Restoring everything feels seamless but can resurrect stale or unsafe state; restoring the minimum and refetching is safer.",
            "Background modes (audio, location, processing) extend life but cost battery and review scrutiny; default suspension is the honest baseline.",
            "@SceneStorage is automatic and cheap but small and non-durable; a database is durable but needs migration and cleanup.",
        ],
        "architecture": [
            "OS -> scene(s) -> window -> view tree",
            "UIApplicationDelegate and UISceneDelegate adaptors at the edges; SwiftUI's scenePhase in the middle",
            "view identity decides when .task starts and when it is cancelled",
            "a model or observer owns the state; views observe it, they do not own the network",
            "a persistence layer (database, files) survives all of the above",
        ],
        "worked_example": (
            "The scene starts active, goes inactive on an interruption, then background: the draft is saved "
            "and the uploads are cancelled. Returning to active refreshes the feed, and a second "
            "background saves the second draft and cancels the refresh: two drafts saved, two uploads "
            "cancelled. For a detail view the user enters and leaves three times and then enters once "
            "more: four loads start. With cancellation on disappear only the last one reaches the server; "
            "without it all four do - three of them updating a view that no longer exists."
        ),
        "skeleton": """TRANSITIONS = {
    ("active", "resign_active"): "inactive",
    # TODO: background and return transitions
}

class Scene:
    def __init__(self):
        self.state = "active"
        self.drafts_saved = 0
        self.uploads = ["resume.pdf"]
        self.cancelled = []

    def handle(self, event):
        # TODO: look up the transition, print it, apply side effects
        ...

class DetailView:
    def __init__(self, cancel_on_disappear=True):
        self.started = []
        self.cancelled = []

    def on_appear(self):
        # TODO: append a load name
        ...

    def on_disappear(self):
        # TODO: cancel the last load when configured to
        ...

    def settle(self):
        # TODO: return the loads that were never cancelled
        ...

# TODO: drive the scene through two background cycles
# TODO: navigate three times with and without cancellation, then compare
""",
        "implementation": """TRANSITIONS = {
    ("active", "resign_active"): "inactive",
    ("inactive", "enter_background"): "background",
    ("background", "return"): "inactive",
    ("inactive", "become_active"): "active",
}


class Scene:
    def __init__(self):
        self.state = "active"
        self.drafts_saved = 0
        self.uploads = ["resume.pdf"]
        self.cancelled = []

    def handle(self, event):
        target = TRANSITIONS.get((self.state, event))
        if target is None:
            print(f"  {self.state}: ignore {event}")
            return
        print(f"  {self.state} --{event}--> {target}")
        self.state = target
        if target == "background":
            self.drafts_saved += 1
            self.cancelled.extend(self.uploads)
            self.uploads = []
        if target == "active":
            self.uploads = ["refresh-feed"]


class DetailView:
    def __init__(self, cancel_on_disappear=True):
        self.cancel_on_disappear = cancel_on_disappear
        self.started = []
        self.cancelled = []

    def on_appear(self):
        self.started.append(f"load-{len(self.started) + 1}")

    def on_disappear(self):
        last = self.started[-1] if self.started else None
        if self.cancel_on_disappear and last and last not in self.cancelled:
            self.cancelled.append(last)

    def settle(self):
        return [task for task in self.started if task not in self.cancelled]


print("scene lifecycle:")
scene = Scene()
for event in ("resign_active", "enter_background", "return", "become_active",
              "resign_active", "enter_background"):
    scene.handle(event)
print("  drafts saved:", scene.drafts_saved, "uploads cancelled:", scene.cancelled)

print()
print("view lifecycle, navigate away and back three times, then settle:")
for cancel in (True, False):
    view = DetailView(cancel_on_disappear=cancel)
    for _ in range(3):
        view.on_appear()
        view.on_disappear()
    view.on_appear()
    label = "with cancel" if cancel else "no cancel  "
    print(f"  {label}: started={view.started} cancelled={view.cancelled}")
    print(f"  {'':11} requests that actually hit the server: {view.settle()}")""",
        "line_notes": [
            "The transition table is the contract: an event that is not listed is ignored, which is what the OS does for invalid sequences.",
            "Side effects live on the target state, not on the event: entering background always saves and cancels, however you got there.",
            "uploads is emptied after cancelling, so a second background cannot cancel the same work twice.",
            "become_active re-creates the refresh work - returning to the foreground is a new start, not a resume.",
            "on_appear appends; it never checks whether a load is already running - the view does not know it was gone.",
            "on_disappear cancels only the last started task, because that is the one still running in this model.",
            "settle() is the honest ledger: what actually reached the server, not what was started.",
        ],
        "expected_output": """scene lifecycle:
  active --resign_active--> inactive
  inactive --enter_background--> background
  background --return--> inactive
  inactive --become_active--> active
  active --resign_active--> inactive
  inactive --enter_background--> background
  drafts saved: 2 uploads cancelled: ['resume.pdf', 'refresh-feed']

view lifecycle, navigate away and back three times, then settle:
  with cancel: started=['load-1', 'load-2', 'load-3', 'load-4'] cancelled=['load-1', 'load-2', 'load-3']
              requests that actually hit the server: ['load-4']
  no cancel  : started=['load-1', 'load-2', 'load-3', 'load-4'] cancelled=[]
              requests that actually hit the server: ['load-1', 'load-2', 'load-3', 'load-4']""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A user reports that a profile screen shows old data and sometimes flashes. Reproduce by "
            "navigating in and out quickly. Instrument onAppear and onDisappear with a counter and print "
            "the task id that each completion belongs to: if a completion arrives after disappear, the "
            "task was not cancelled. Check whether the work was started in onAppear with an unstructured "
            "Task, whether a closure captured the old view instead of the model, and whether the model is "
            "recreated on every appearance. Fix by owning the work in a model, keying it with .task(id:), "
            "and checking Task.isCancelled before applying the result. Then test backgrounding during the "
            "load: the OS may suspend the app, so the result must be re-fetched on return, not assumed."
        ),
        "followups": [
            {
                "q": "What is the difference between app, scene and view lifecycle?",
                "a": "The app is the process (launch, foreground, background, terminate). A scene is one UI instance - on iPad there can be several - with active, inactive and background states. A view is a node in the tree that appears and disappears as the user navigates. Work should belong to the narrowest lifetime that can own it: UI to the view, shared session state to the scene, background downloads to the app or the system.",
            },
            {
                "q": "Why is onAppear not enough for loading data?",
                "a": "It fires on every appearance - navigating back, switching tabs, dismissing a sheet - so it repeats work, and it can fire before layout is final. Its task is not cancelled unless you use .task, which SwiftUI ties to the view's lifetime. Use .task(id:) so the work restarts only when the id changes and is cancelled on disappear, or move the work into a model that outlives the view.",
            },
            {
                "q": "How do you keep a download going when the app is backgrounded?",
                "a": "Use URLSession's background configuration so the system owns the transfer and can finish it while the app is suspended; a short beginBackgroundTask buys a small, system-decided window for quick work. Heavy work belongs in background processing or a server, not in a view task. When the app returns, read the transfer's state from the session, not from memory.",
            },
            {
                "q": "What happens to a Task when its view disappears?",
                "a": "A SwiftUI .task is cancelled automatically; a Task you created yourself keeps running unless you cancel it. Cancellation is cooperative: the task must check Task.isCancelled or call cancellation-aware APIs that throw. If it ignores cancellation it will finish and can apply its result to a view that is gone - the stale-update bug.",
            },
            {
                "q": "Which state do you restore after termination?",
                "a": "The minimum the user needs to resume: navigation position, draft text, in-progress form answers - small things in @SceneStorage, real drafts in the database. Do not restore stale server data; refetch it on launch. Restoring everything can resurrect an old approval decision or a stale price, which is worse than a short loading state.",
            },
        ],
        "spoken_answer": (
            "On iOS I separate three lifetimes. The app process can be backgrounded or killed by the "
            "system. A scene has active, inactive and background states - inactive during an interruption, "
            "background when it leaves the screen. A view appears and disappears many times. So I save "
            "drafts at the scene boundary - on background - and I cancel work at the view boundary, on "
            "disappear, because the view that started it is gone. Cancellation is cooperative, so long "
            "loops check isCancelled. In the lesson, navigating away and back four times starts four loads; "
            "with cancellation only one reaches the server, without it all four do. The same logic says: "
            "never tie once-per-app work to onAppear, and refetch on return to active instead of trusting "
            "memory."
        ),
        "project_drill": [
            {
                "q": "app/api/static/sw.js has an install, an activate and a fetch handler. What is the lifecycle analogue, and what do skipWaiting and clients.claim change?",
                "a": "install -> activate is like launch -> foreground for the worker: install pre-caches the app shell, activate cleans old caches and takes control. skipWaiting and clients.claim make the new worker take over immediately instead of waiting for the next navigation, which is convenient but risks a page loaded with old assets talking to a new worker. The cache name is versioned (job-agent-shell-v1), so the mitigation is to bump it whenever the assets change.",
            },
            {
                "q": "sw.js caches only /static/ and deliberately never HTML or API responses. Why is that the same discipline as state restoration?",
                "a": "Because both decide what may survive a lifetime boundary. Static CSS, JS and icons are non-personal and safe to keep; HTML and API responses can contain applications, approval decisions and personal documents, and a shared cache would outlive the session. Restoring a draft is safe; restoring an approval decision is not - you refetch it. The comment at the top of sw.js states the rule, which is what a good lifecycle policy should do.",
            },
            {
                "q": "app/api/static/app.js registers the service worker inside window.addEventListener('load', ...). Why not register immediately?",
                "a": "Registration is not urgent and installing the worker competes with the first render and the page's own requests for bandwidth and CPU. Waiting for load puts the first paint first. On a slow phone that difference is visible; on a desktop it is not, which is exactly why you decide it from the user's device, not from your desk.",
            },
            {
                "q": "base.html sets apple-mobile-web-app-capable and a black-translucent status bar, and manifest.webmanifest sets display: standalone. What lifecycle difference does standalone mode create?",
                "a": "There is no browser tab, back button or reload affordance: the page is the app. When the user leaves and returns, iOS may resume the same page or kill it, and there is no tab history to recover a lost state - so restoration and refetch-on-resume matter more, not less. black-translucent also draws under the status bar, so safe-area insets become a layout concern on top of the lifecycle one.",
            },
            {
                "q": "app.js has no visibilitychange handler. If a user starts the daily run form and backgrounds the home-screen app, what happens?",
                "a": "iOS may freeze or kill the page, so the POST can be aborted even though the server may already be running the job; on return the UI has no idea what happened. The data-confirm dialog stops an accidental double-submit, but it cannot stop a killed request. The right design is server-owned, idempotent work plus a status refetch on resume - the client is a view of the run, not the run itself. This is a real gap in the current PWA, stated as a gap, not a feature.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then add the event become_active while in background and explain the "
            "ignored line. Finally flip cancel_on_disappear to False and write one sentence about which "
            "user-visible bug the extra requests would cause."
        ),
        "common_errors": [
            "Starting network work in onAppear without tying it to the view's lifetime",
            "Treating onAppear as once per app session",
            "Assuming a backgrounded app keeps running",
            "Saving state only when the user taps save, not when the OS backgrounds the app",
            "Ignoring Task.isCancelled inside long loops",
            "Restoring stale server data as if it were a draft",
        ],
        "modifications": [
            "Add a second scene to the model and show that backgrounding one does not background the other.",
            "Add an inactive -> active transition without background and confirm no draft is saved.",
            "Make the upload list survive one background cycle and explain the policy change.",
            "Count how many times onAppear fires per navigation and compare with .task(id:).",
        ],
        "challenge": (
            "Add state restoration to the model: persist a draft on background, restore it on active, and "
            "write assertions that a killed-and-restarted app loses no draft but never shows stale feed "
            "data. Explain which storage you chose for each piece and why."
        ),
        "interview": [
            {"q": "Explain the iOS app, scene and view lifecycle and where you put work.", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Why does a network call fire twice when navigating back?", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you save state when the app is backgrounded?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
    "mob-mobile-networking": {
        "depth": "full",
        "intro": (
            "In one sentence: a mobile network is an unreliable, slow, metered link that can vanish "
            "between two packets, so every request needs a timeout, only idempotent requests may be "
            "retried, and the cache is the only thing that works offline. This lesson simulates a flaky "
            "GET, a POST that must not be replayed, and the cache decisions for fresh, stale and offline "
            "cases."
        ),
        "what": (
            "Mobile networking is client design for a network that is slow, lossy, metered and constantly "
            "changing - Wi-Fi to cellular, online to offline, high latency to no route. The building "
            "blocks are timeouts and deadlines, retry classification with exponential backoff, "
            "idempotency keys for writes, caching with ETag and Cache-Control, offline queues, "
            "connectivity awareness and, only with a rotation plan, certificate pinning."
        ),
        "why": (
            "A missing timeout hangs the UI forever; a blind retry can double-submit an application; a "
            "radio wake-up costs battery; a prefetch costs a metered user real money; offline is normal on "
            "a phone, not an edge case. And certificate pinning without a backup pin can brick every "
            "installed app on a certificate rotation. These are the decisions an interviewer probes because "
            "each one has a failure mode that only appears in the field."
        ),
        "where": [
            "A dashboard on a train that must show the last known data",
            "A form submit that must not create two applications",
            "An upload that should resume after a dropped connection",
            "An app that prefetches images on Wi-Fi but not on cellular",
            "A pinned API client that must survive a certificate rotation",
        ],
        "how": [
            "Give every request a connect timeout, a read timeout and a total deadline.",
            "Classify failures: retry timeouts, 5xx and 429 (respecting Retry-After) only for idempotent methods.",
            "Never retry a non-idempotent write blindly; attach an idempotency key so the server can dedupe.",
            "Back off exponentially with a cap and jitter, so clients do not retry in lockstep after an outage.",
            "Cache with Cache-Control and ETag: serve fresh from cache, revalidate stale with If-None-Match (a 304 has no body), serve stale with an offline label when there is no network.",
            "Queue writes while offline and replay them in order, with their idempotency keys, when connectivity returns.",
            "Treat connectivity APIs as hints - the request can still fail - and always handle the failure.",
            "Pin certificates only with a backup pin and a rotation plan, or rely on the platform trust store.",
        ],
        "tradeoffs": [
            "Retrying improves success on flaky links but risks duplicate writes without idempotency.",
            "A longer timeout succeeds more often but makes the user wait longer for a failure.",
            "Aggressive caching saves data and works offline but serves stale data - acceptable for reading, not for approvals.",
            "Prefetching feels instant but spends the user's data and battery.",
            "Certificate pinning raises MITM resistance but lowers availability if rotation goes wrong.",
            "WebSocket keeps a live connection but drains battery; polling is simpler but costs requests; push is efficient but adds infrastructure.",
        ],
        "architecture": [
            "UI -> repository/model -> cache (memory, disk) -> HTTP client -> interceptors (auth, retry, cache) -> OS radio",
            "service worker as an app-shell cache for static assets, never for personal data",
            "server side: idempotency keys, conditional requests, rate limits, Retry-After",
            "observability: per-attempt logs with latency, status and whether it was retried",
        ],
        "worked_example": (
            "A GET hits a 1.0s timeout, waits 0.5s, gets a 503 after 0.2s, waits 1.0s, then succeeds in "
            "0.3s: 3.0s total. The worst case with a 1s timeout is 4.5s - three attempts plus 1.5s of "
            "backoff - not 3s. A POST with the same timeout is not retried and gives up at 1.0s, because "
            "the write may already have happened. The cache serves a fresh entry for 0 bytes; a stale "
            "entry revalidates and gets a 304 for 0 bytes; offline it serves the 1840-byte stale body with "
            "a label instead of an error."
        ),
        "skeleton": """RETRYABLE = {"timeout", "500", "503"}

def request(method, path, outcomes, base=0.5, cap=4.0, max_attempts=3):
    now = 0.0
    for attempt, (kind, latency, size) in enumerate(outcomes, 1):
        # TODO: advance the clock, print the attempt
        # TODO: on ok, return; decide retry from method, kind and attempt
        # TODO: otherwise print the backoff wait
        ...

# TODO: a GET that times out, gets 503, then succeeds
# TODO: a POST that times out
# TODO: cache decisions for fresh, stale online and offline
""",
        "implementation": """RETRYABLE = {"timeout", "500", "503"}


def request(method, path, outcomes, base=0.5, cap=4.0, max_attempts=3):
    now = 0.0
    for attempt, (kind, latency, size) in enumerate(outcomes, 1):
        now += latency
        print(f"  {method} {path} attempt {attempt}: {kind} after {latency:.1f}s (t={now:.1f}s)")
        if kind == "ok":
            print(f"  -> 200, {size} bytes, done at {now:.1f}s")
            return now
        retry = method == "GET" and kind in RETRYABLE and attempt < max_attempts
        if not retry:
            print(f"  -> give up: {method} is not safe to replay after {kind}, at {now:.1f}s")
            return now
        wait = min(cap, base * 2 ** (attempt - 1))
        now += wait
        print(f"  -> backoff {wait:.1f}s (t={now:.1f}s)")


print("GET with a flaky connection:")
t = request("GET", "/api/jobs", [("timeout", 1.0, 0), ("503", 0.2, 0), ("ok", 0.3, 1840)])
print(f"  worst case with a 1.0s timeout: {3 * 1.0 + 0.5 + 1.0:.1f}s, not {3 * 1.0:.1f}s")
print()

print("POST with the same failure:")
request("POST", "/api/apply", [("timeout", 1.0, 0)])

print()
print("cache decisions:")
cache = {"etag": 'W/"v3"', "bytes": 1840, "max_age": 60}
for age, network in ((30, "online"), (90, "online"), (90, "offline")):
    if age <= cache["max_age"]:
        print(f"  age {age:3}s {network:7}: fresh hit, 0 bytes")
    elif network == "online":
        print(f"  age {age:3}s {network:7}: conditional GET If-None-Match {cache['etag']} -> 304, 0 bytes")
    else:
        print(f"  age {age:3}s {network:7}: stale hit, {cache['bytes']} bytes, label it offline")""",
        "line_notes": [
            "The clock is advanced by latency first, then by the backoff wait: the total is the sum of both, which is why it is 3.0s and not 1.5s.",
            "The retry condition checks the method before the error: a retryable error on a POST is still not retryable.",
            "attempt < max_attempts bounds the loop even if every attempt fails - without it the backoff would grow forever.",
            "wait = min(cap, base * 2 ** (attempt - 1)) is exponential with a ceiling: 0.5, 1.0, 2.0, 4.0, 4.0...",
            "The POST branch proves the point: one timeout, no replay, because the write may have happened.",
            "The cache loop is the offline story: fresh -> 0 bytes, stale online -> 304 with 0 body bytes, offline -> serve the stale body but say so.",
            "A 304 still costs a round trip; the saving is the body, not the latency.",
        ],
        "expected_output": """GET with a flaky connection:
  GET /api/jobs attempt 1: timeout after 1.0s (t=1.0s)
  -> backoff 0.5s (t=1.5s)
  GET /api/jobs attempt 2: 503 after 0.2s (t=1.7s)
  -> backoff 1.0s (t=2.7s)
  GET /api/jobs attempt 3: ok after 0.3s (t=3.0s)
  -> 200, 1840 bytes, done at 3.0s
  worst case with a 1.0s timeout: 4.5s, not 3.0s

POST with the same failure:
  POST /api/apply attempt 1: timeout after 1.0s (t=1.0s)
  -> give up: POST is not safe to replay after timeout, at 1.0s

cache decisions:
  age  30s online : fresh hit, 0 bytes
  age  90s online : conditional GET If-None-Match W/"v3" -> 304, 0 bytes
  age  90s offline: stale hit, 1840 bytes, label it offline""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "Users report duplicate job applications after using the app on a weak connection. Do not start "
            "by removing retries. First find the evidence: server logs of two POSTs with the same payload "
            "and no idempotency key, and client logs showing a timeout followed by a retry. The timeout "
            "does not prove the write failed - it proves the response did not arrive. Fix in order: make "
            "the endpoint idempotent with a client-generated key, retry only with that key, and surface "
            "the server's answer instead of guessing. Then check the cache: an offline queue that replays "
            "the same POST twice has the same bug. Finally reproduce with a latency proxy and confirm one "
            "application row, not two."
        ),
        "followups": [
            {
                "q": "Why not retry a POST?",
                "a": "Because the write may have succeeded before the timeout, and a retry would do it twice - two applications, two charges. GET, PUT and DELETE are idempotent by HTTP semantics; POST is not. If the operation must be retried, give it an idempotency key that the server records, so a replay returns the first result instead of doing the work again.",
            },
            {
                "q": "What does idempotent mean, precisely?",
                "a": "The same effect whether the request is executed once or many times. It is about the server's state, not the response body: PUT with the full new state and DELETE are idempotent, POST that appends is not. A retried GET is safe because it changes nothing. A retried POST with an Idempotency-Key header is safe only because the server enforces the dedupe.",
            },
            {
                "q": "Exponential backoff with jitter - why jitter?",
                "a": "Without it, every client that failed during an outage retries at exactly the same moments, producing a second spike just as the server recovers. Jitter spreads the retries across the window; full jitter picks a random time between zero and the exponential cap. It costs nothing and turns a thundering herd into a smooth ramp.",
            },
            {
                "q": "When is stale data better than no data?",
                "a": "For read-only screens where the user needs context: showing yesterday's jobs with an 'offline, last updated ...' label beats an error page. It is never acceptable for decisions or writes - an approval or submission must confirm with the server. The rule is to label the staleness, not to hide it, and to keep the age visible.",
            },
            {
                "q": "Is certificate pinning worth it?",
                "a": "It protects against a compromised certificate authority or a corporate MITM, at the cost of availability: rotate the certificate without shipping an update and the app stops working entirely. So pin only with a backup pin, ideally the SPKI of an intermediate, and only if you can ship a new version quickly. For a local-only PWA on 127.0.0.1 the platform trust store is already the right answer.",
            },
        ],
        "spoken_answer": (
            "Mobile networking is the assumption that the network is hostile: slow, lossy, metered and "
            "changing. So I put a timeout and a deadline on every request, and I retry only idempotent "
            "requests - GET, or a POST with an idempotency key - with exponential backoff, a cap and "
            "jitter. In the lesson a GET with a timeout, a 503 and a success takes 3.0 seconds, and the "
            "worst case is 4.5, not 3. A POST gets one timeout and is not replayed. Then caching: a fresh "
            "hit costs zero bytes, a stale revalidation gets a 304 with no body, and offline I serve the "
            "stale body with a label instead of an error. Connectivity is a hint; the failure path is the "
            "design."
        ),
        "project_drill": [
            {
                "q": "app/api/static/sw.js serves /static/ cache-first but never caches HTML or API responses. Why cache-first for static and not for data?",
                "a": "Cache-first is safe exactly when staleness is harmless: CSS, JS and icons are non-personal and change only on deployment, and a fast local hit is the point. HTML and API responses can contain personal applications and approval decisions, and a cached copy would outlive the session - the file's own comment says this. So the cache policy follows the data's lifetime, which is the same rule as deciding what to restore after backgrounding.",
            },
            {
                "q": "app.js registers the service worker, but the dashboard forms are plain HTML POSTs, not fetch calls. What does that mean for retries and duplicate submissions on a flaky connection?",
                "a": "The browser owns the request: there is no client-side retry to misconfigure, but there is also no idempotency key, and a reload of a POST result can re-submit it (the browser asks first), while a timeout can leave the server having processed it. The data-confirm dialog guards intent, not delivery. The protection has to be server-side - the run must be idempotent or the UI must read status instead of re-posting.",
            },
            {
                "q": "The fetch handler returns cache match or fetch(request), with no timeout or offline fallback for navigation. What happens offline?",
                "a": "Navigation requests are not in the cache, so they go to the network and fail with the browser's offline page; only the static assets come from the cache. That is a deliberate privacy trade, not an accident, but the user experience is unfinished. An offline fallback page - or a stale-while-revalidate shell that is not personal - would be the next step; caching the personal HTML is not.",
            },
            {
                "q": "The manifest sets display: standalone and orientation: any. Why does the network strategy matter more in standalone mode?",
                "a": "There is no browser chrome: no reload button, no offline dinosaur, no address bar showing that the server is unreachable. A failed navigation looks like a broken app. So the app must show its own offline state, with the last successful refresh time, and retry visibly. The orientation choice also matters for layout, but the network is what makes the difference between 'app' and 'white screen'.",
            },
            {
                "q": "The dashboard has no connectivity indicator. How would you add one without trusting it?",
                "a": "Listen to online/offline events as hints for the UI, but keep handling request failures as the source of truth - a device can be 'online' with no route to the server. Show the last successful refresh time, which is evidence, rather than an 'online' badge, which is a guess. When a request fails, mark the data stale and offer retry; when it succeeds, update the timestamp. That is the same label-the-staleness rule as the cache.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then give the GET a fourth attempt and predict the new total before "
            "running. Finally set the POST method to PUT and explain why the retry now happens - and what "
            "the server must guarantee for that to be safe."
        ),
        "common_errors": [
            "No timeout, so a dead connection hangs the screen",
            "Retrying every failed request, including POSTs",
            "Retrying instantly with no backoff or jitter",
            "Caching personal data in a shared or long-lived cache",
            "Treating navigator.onLine as proof that the server is reachable",
            "Pinning certificates with no backup pin or rotation plan",
        ],
        "modifications": [
            "Add jitter to the backoff and print the new timeline for a fixed seed.",
            "Give the POST an idempotency key and allow one retry; explain what the server must store.",
            "Make the cache entry max_age 120 and re-run the three cases.",
            "Add a 429 with Retry-After: 2 and honour it instead of the exponential wait.",
        ],
        "challenge": (
            "Implement an offline write queue: POSTs are stored with an idempotency key, replayed in order "
            "when a fake network comes back, and dropped with a message after three failures. Show that "
            "the server sees each key once and that ordering is preserved."
        ),
        "interview": [
            {"q": "How do you design a mobile client for an unreliable network?", "company": "Swiggy", "evidence": "COMMON PATTERN"},
            {"q": "Why is retrying a POST dangerous, and how do you make it safe?", "company": "Razorpay", "evidence": "COMMON PATTERN"},
            {"q": "Explain caching strategies: fresh, stale and offline.", "company": "Flipkart", "evidence": "COMMON PATTERN"},
        ],
    },
    "prof-communication": {
        "depth": "full",
        "intro": (
            "In one sentence: good technical communication answers first, supports with the minimum "
            "evidence, separates facts from opinions and ends with the ask - so the reader can decide "
            "without reading everything. This lesson measures where the lead appears, counts hedges and "
            "checks for an ask in two updates and two interview answers, then formats a structured status."
        ),
        "what": (
            "Communication for engineers is conveying technical information so a reader or listener can "
            "decide or act: written status updates, design reviews, incident notes, code review comments "
            "and interview answers. The structure is decision or answer first, then evidence, then "
            "detail, then the ask - with opinions and uncertainty labelled as such."
        ),
        "why": (
            "Work is coordinated through communication: a buried lead costs every reader time, an "
            "unlabelled opinion gets treated as a fact, and a missing ask means nobody can act. In an "
            "interview the same knowledge scores differently depending on whether the answer arrives in "
            "the first sentence or the last. Clear writing is also a thinking tool: if the decision cannot "
            "be stated in one sentence, it may not be decided yet."
        ),
        "where": [
            "Daily status updates and standups",
            "Design reviews and architecture documents",
            "Incident notes and postmortems",
            "Code review comments",
            "Interview answers and follow-ups",
            "Async written decisions on a team spread across time zones",
        ],
        "how": [
            "Write the first sentence as if it were the only one read: the decision, the answer or the blocker.",
            "Give the minimum evidence that supports it - numbers, a reproduction, a link - not every detail.",
            "Label opinion as opinion and uncertainty as uncertainty: 'I estimate', 'not measured'.",
            "End with the ask: what you need, from whom, by when - or explicitly say it is FYI.",
            "Match depth to the audience: the same incident to a PM and to an engineer is the same facts in a different order.",
            "In an interview, answer the question in one sentence, then the mechanism, then an example, then the trade-off.",
            "For status: what changed, what is blocked, what you need.",
            "For reviews: separate blocking issues from nits from questions, and say which is which.",
        ],
        "tradeoffs": [
            "Brevity is kind to the reader but an update that omits the risk is worse than a longer one.",
            "Written communication scales and is reviewable; a call resolves ambiguity faster - choose by ambiguity, not by habit.",
            "Confidence moves people to act but false confidence hides uncertainty; over-hedging hides the recommendation. Label uncertainty instead of hedging everything.",
            "Experts want the mechanism, managers want the consequence: same facts, different order, not different content.",
            "Proactive updates prevent surprises but become noise if they are not decision-oriented.",
        ],
        "architecture": [
            "headline: decision, answer or blocker",
            "evidence: facts, numbers, source",
            "detail: mechanism, alternatives considered",
            "risk and uncertainty: what could change the conclusion",
            "ask: what you need next",
            "audience adaptation: reorder and trim, do not rewrite from scratch",
        ],
        "worked_example": (
            "Both updates are 27 words. The bad one reaches the word 'decision' at position 21, contains "
            "two hedge words and no ask; the good one leads at position 1 with zero hedges and an explicit "
            "ask. In the interview answers the bad one says 'quarantine' at word 31 of 32, the good one at "
            "word 1 of 22 - the same knowledge, a completely different time-to-answer. The structured "
            "status then shows the shape: decision, evidence, detail, ask, in that order."
        ),
        "skeleton": """FILLER = {"maybe", "just", "actually", "basically", "think", "sort", "kind", "really"}

BAD = "..."
GOOD = "..."

def lead_position(text, keyword):
    # TODO: 1-based position of the first word containing keyword
    ...

def audit(text):
    # TODO: return words, lead position, filler count, has-ask
    ...

def format_update(decision, evidence, detail, ask=None):
    # TODO: decision, evidence, detail, ask in that order
    ...

# TODO: print the table for the two updates
# TODO: print the lead position for the two interview answers
# TODO: print one formatted status
""",
        "implementation": """FILLER = {"maybe", "just", "actually", "basically", "think", "sort", "kind", "really"}

BAD = (
    "So I was looking at the pipeline and there were maybe many issues and I think "
    "after a while the decision is to roll back the deploy."
)
GOOD = (
    "Decision: roll back the deploy. Evidence: 3 of 5 tests failed after the change. "
    "Detail: the failing test is the checkout one. Ask: approve the rollback PR."
)
BAD_ANSWER = (
    "Yeah so flaky tests are a common problem and in my last project we had one and "
    "we spent a lot of time on it and eventually we decided to quarantine it."
)
GOOD_ANSWER = (
    "Quarantine the test first, then fix the root cause: the flaky one shared a clock. "
    "I unquarantined it after 50 green runs."
)


def lead_position(text, keyword):
    for position, word in enumerate(text.split(), 1):
        if keyword in word.lower():
            return position
    return len(text.split())


def audit(text):
    words = text.split()
    filler = sum(word.strip(".,:").lower() in FILLER for word in words)
    ask = "?" in text or "ask:" in text.lower() or "please" in text.lower()
    return len(words), lead_position(text, "decision"), filler, ask


def format_update(decision, evidence, detail, ask=None):
    lines = [
        f"Decision: {decision}",
        f"Evidence: {'; '.join(evidence)}",
        f"Detail: {'; '.join(detail)}",
    ]
    lines.append(f"Ask: {ask}" if ask else "Ask: none - this is FYI only")
    return "\\n".join(lines)


print(f"{'update':<10} {'words':>5} {'lead@':>5} {'filler':>6} {'ask':>3}")
for name, text in (("bad", BAD), ("good", GOOD)):
    words, lead, filler, ask = audit(text)
    print(f"{name:<10} {words:>5} {lead:>5} {filler:>6} {str(ask):>3}")

print()
print("interview answers, lead@ is where the answer word appears:")
for name, text, keyword in (
    ("bad", BAD_ANSWER, "quarantine"),
    ("good", GOOD_ANSWER, "quarantine"),
):
    print(f"  {name:<5} words={len(text.split()):>3} lead@{lead_position(text, keyword):>3}")

print()
print(format_update(
    "pause the nightly import",
    ["2 of 3 runs failed on the same feed", "the feed returns 500 since 02:00"],
    ["retry storm hit the rate limit", "fix is a 1-line backoff change"],
    "approve the hotfix, ETA 30 minutes",
))""",
        "line_notes": [
            "lead_position is the measurement: where the reader meets the decision, counted in words.",
            "The bad update is not longer than the good one - 27 words each - so length is not the problem.",
            "FILLER counts hedges; 'maybe' and 'think' are the two that show up.",
            "The ask check accepts a question mark, an explicit Ask: label or 'please' - the point is that an ask exists.",
            "format_update enforces the order by construction: decision, evidence, detail, ask.",
            "The interview loop reuses lead_position with a different keyword, which is why it generalises beyond status updates.",
        ],
        "expected_output": """update     words lead@ filler ask
bad           27    21      2 False
good          27     1      0 True

interview answers, lead@ is where the answer word appears:
  bad   words= 32 lead@ 31
  good  words= 22 lead@  1

Decision: pause the nightly import
Evidence: 2 of 3 runs failed on the same feed; the feed returns 500 since 02:00
Detail: retry storm hit the rate limit; fix is a 1-line backoff change
Ask: approve the hotfix, ETA 30 minutes""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A design review ends without a decision and everyone blames the meeting. Read the document "
            "that was sent: it opens with three pages of background, the recommendation appears in "
            "section 4, two opinions are phrased as facts, and there is no explicit ask. Do not fix the "
            "meeting first - fix the document: lead with the recommendation and the decision you need, "
            "mark the evidence, separate 'measured' from 'I believe', and end with the ask and the "
            "deadline. Then check whether the meeting still fails; if it does, the disagreement is about "
            "the evidence, and the next step is a specific experiment, not more prose."
        ),
        "followups": [
            {
                "q": "How do you communicate uncertainty without sounding unsure?",
                "a": "Label it precisely instead of hedging globally: 'measured: 12% failure rate; not measured: the cause' is confident about what is known and explicit about what is not. Give a range and say what would narrow it. 'Maybe it's flaky' hides both the number and the next step; 'two of eight runs failed, I suspect the clock, I am testing that next' does not.",
            },
            {
                "q": "How do you explain a technical trade-off to a PM?",
                "a": "Start with the consequence for the user or the business, then the recommendation, then the cost. One sentence of mechanism at most, and offer the detail if asked. 'Caching makes the dashboard instant but can show yesterday's jobs; I recommend caching reads for 5 minutes and never for approvals' is a trade-off a PM can decide. Leading with the cache invalidation strategy is not.",
            },
            {
                "q": "What do you do when you disagree in a design review?",
                "a": "Turn the disagreement into a question about evidence: what would have to be true for each option, and how could we check it cheaply? Disagree on facts and constraints, not on taste; if it is taste, say so and let the owner decide. Record the decision and the reason, including a dissenting note, so the next person understands why, not just what.",
            },
            {
                "q": "How do you give critical code review feedback?",
                "a": "Be specific, about the code, with a reason and a suggested fix, and rank it: blocking, non-blocking, question. 'This retries the POST, so a timeout can double-charge - use an idempotency key' beats 'this is wrong'. Ask a question when you are not sure, and say which comments are nits so the author knows what must change.",
            },
            {
                "q": "How is an interview answer different from a status update?",
                "a": "Both need a lead, but an interview answer leads with the answer to the question that was asked, then shows the mechanism, an example and a trade-off - the detail is the point. A status update leads with a decision the reader did not ask about yet, and the detail is optional. In an interview, burying the answer at word 31 signals that you know things but cannot prioritise them.",
            },
        ],
        "spoken_answer": (
            "I communicate in the order decision, evidence, detail, ask. The first sentence should work "
            "alone, because many readers stop there. Evidence is the minimum that supports the decision "
            "- numbers, a reproduction, a link - and I label opinions and uncertainty instead of hedging "
            "everything. Then I say what I need and by when, or explicitly that it is FYI. In the lesson "
            "two 27-word updates differ only in order: the bad one reaches the decision at word 21 with "
            "two hedges and no ask, the good one at word 1 with an ask. The same holds in interviews: the "
            "bad answer says quarantine at word 31 of 32, the good one at word 1 of 22. It is the same "
            "knowledge, delivered so the listener can use it."
        ),
        "project_drill": [
            {
                "q": "README.md opens with a bold one-line value proposition and the person it is for. Why does that beat starting with installation?",
                "a": "The reader decides in one sentence whether the project applies to them; installation only matters after that decision. Leading with the audience and the value respects the reader's time and sets the depth for everything after. Installation is still there - it is just where it belongs, in the detail section.",
            },
            {
                "q": "docs/SECURITY.md is a risk -> mitigation table. What does that structure buy?",
                "a": "Every claim pairs a threat with a concrete control, so a reviewer can audit row by row and see which risks are accepted versus handled. It separates facts (the defaults in config, the allow-list) from intentions, and it makes an omission visible as a missing row. That is evidence-first writing in documentation form.",
            },
            {
                "q": "docs/COACH.md lists the coach modes as Mode / Route / What happens. Why a table instead of prose?",
                "a": "Consistent fields for every mode, no repetition, and the reader can scan for their route instead of reading paragraphs. A table also exposes inconsistencies - a mode with no route or no description is visibly empty. Prose hides the same gap in a sentence.",
            },
            {
                "q": "app/tracking/reports.py writes an 'Honest shortfall' line with the number of missing applications. Why is that good communication?",
                "a": "It states the measured number, names the target, and says what was not done and why - instead of padding the count or hiding the gap. The reader can trust the rest of the report because the uncomfortable number is there. That is the same principle as labelling stale cache data: show the limitation, do not smooth it over.",
            },
            {
                "q": "Commit messages in this repo use docs:, feat:, fix: and chore:. How does that prefix help?",
                "a": "The first word tells the reader what kind of change to expect - the lead of the commit - so history is scannable and filterable, and a reviewer knows whether a diff is behaviour or prose. It is a small contract, but it makes a log of hundreds of commits usable, which is the whole point of a lead.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then rewrite the bad update so that it keeps every fact but leads "
            "with the decision, and predict its lead@ value before running. Finally label the one opinion "
            "in it explicitly."
        ),
        "common_errors": [
            "Starting with background and reaching the point at the end",
            "Presenting an opinion with the same tone as a measurement",
            "Hedging everything so the recommendation disappears",
            "No ask, so nobody knows what to do next",
            "Giving the same depth to a PM and to an engineer",
            "In an interview, answering a different, easier question"
        ],
        "modifications": [
            "Add a 'Risk:' line to format_update and re-print the status.",
            "Count how many words follow the ask - the longer the tail, the weaker the ask.",
            "Rewrite the bad interview answer to lead with the answer and measure it again.",
            "Make the filler set stricter (add 'so' and 'yeah') and see how the counts change."
        ],
        "challenge": (
            "Build a small review-comment formatter that takes a list of findings with severity "
            "(blocking, non-blocking, question), a location and a suggestion, and prints them ordered by "
            "severity with the blocking ones first. Then write the same finding at each severity and "
            "explain how the wording changes."
        ),
        "interview": [
            {"q": "How do you explain a technical trade-off to a PM?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Tell me about a time you disagreed with a teammate on a design.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you handle a review where the author disagrees with your blocking comment?", "company": "Zoho", "evidence": "COMMON PATTERN"},
        ],
    },
    "prof-research": {
        "depth": "full",
        "intro": (
            "In one sentence: research is a pre-registered question with a fair measurement - declare the "
            "metric and the bar before looking, keep a control, record every result including the "
            "negative ones, and let the rule decide. This lesson scores two retrieval variants on eight "
            "labelled queries, shows a mean delta of -0.012 with a standard error of 0.099, and "
            "demonstrates that stopping when the running mean looked good would have shipped a regression."
        ),
        "what": (
            "Research and experimentation is systematic investigation: form a question, state a "
            "hypothesis, design the smallest experiment that could disprove it, measure against a "
            "control, and record the result. It includes reading papers critically - checking the "
            "baseline, the dataset and what was actually measured - and keeping negative results so the "
            "next person does not repeat the dead end."
        ),
        "why": (
            "Without it, choices are fashion and cannot be defended or revisited. With it, a change can be "
            "compared fairly, a claim can be checked, and a failure teaches something. Peeking at results "
            "and stopping when they look good inflates false positives: in the lesson the running mean is "
            "above the bar for queries 2 to 5 and below it at the end. Pre-registration is what makes the "
            "difference between a test and a story."
        ),
        "where": [
            "Comparing two retrieval or ranking strategies",
            "Choosing a model or a prompt with an eval set",
            "Reading a paper before adopting its method",
            "Debugging a hard issue by bisecting causes",
            "Deciding whether a new feature improved a product metric",
            "Recording why an approach was abandoned",
        ],
        "how": [
            "State the question and the hypothesis with a predicted outcome.",
            "Choose one primary metric, a threshold and guardrails before running.",
            "Keep a control: the baseline on the same data and the same queries.",
            "Design the smallest experiment that could disprove the hypothesis.",
            "Run it on all the data and compare per item, paired.",
            "Report the mean, the spread or standard error, wins/losses and the worst case - not just the mean.",
            "Record the result with enough detail to reproduce: data, metric, code, environment, raw numbers.",
            "Decide by the pre-registered rule; do not move the goalposts after seeing the result.",
            "If inconclusive, say what would increase power instead of shipping on a hunch.",
        ],
        "tradeoffs": [
            "Offline evaluation is cheap, reproducible and can be wrong; online A/B is real but slow, noisy and risky.",
            "One primary metric avoids cherry-picking; many metrics give a fuller picture and multiple comparisons.",
            "More queries increase power but cost labelling time.",
            "Strict guardrails protect the product but may block a real mean gain - decide the rule in advance.",
            "Publishing a negative result costs face and saves everyone else the same experiment.",
            "Exploration finds surprises; exploitation ships what is known - research budgets are the trade.",
        ],
        "architecture": [
            "question and hypothesis",
            "protocol: metric, threshold, guardrail, data, control - fixed before running",
            "measurement: per-item paired scores",
            "analysis: mean delta, standard error, wins/losses, worst case",
            "decision and log: verdict plus reasons, including the negatives",
            "follow-up: what would change the conclusion",
        ],
        "worked_example": (
            "Eight queries, nDCG@3 per query. The variant wins big on 'meal cap' (+0.380) and 'sick "
            "leave' (+0.330) but loses just as big on 'laptop replacement' and 'receipts' (-0.380 each). "
            "The mean delta is -0.012 with a standard error of 0.099: the estimate is within one standard "
            "error of zero, 3 wins against 4 losses, and the pre-registered rule (mean >= +0.05, no query "
            "below -0.25) fails twice. The running mean was +0.165 after two queries - above the bar - and "
            "only fell below it after query 6. Stopping early would have shipped the regression."
        ),
        "skeleton": """import math
import statistics

QUERIES = [
    # (name, baseline grades, variant grades)
    ("casual leave", [2, 1, 0], [2, 0, 1]),
    # TODO: more queries
]
K = 3
MIN_DELTA = 0.05
MAX_REGRESSION = 0.25

def dcg(grades):
    # TODO: sum grade / log2(rank + 1)
    ...

def ndcg(grades):
    # TODO: dcg / ideal dcg, 0 when ideal is 0
    ...

# TODO: pre-register the rule, print the per-query table
# TODO: print the running mean after each query (the peeking trap)
# TODO: print mean delta, se, wins/losses, worst query
# TODO: decide with the rule and record the log
""",
        "implementation": """import math
import statistics

QUERIES = [
    ("casual leave", [2, 1, 0], [2, 0, 1]),
    ("meal cap", [0, 1, 2], [2, 1, 0]),
    ("lost laptop", [2, 0, 1], [2, 1, 0]),
    ("expense deadline", [1, 0, 0], [1, 0, 0]),
    ("parental leave", [2, 1, 0], [2, 0, 1]),
    ("laptop replacement", [2, 1, 0], [0, 1, 2]),
    ("sick leave", [0, 2, 1], [2, 1, 0]),
    ("receipts", [1, 1, 0], [0, 1, 2]),
]
K = 3
METRIC = "mean nDCG@3"
MIN_DELTA = 0.05
MAX_REGRESSION = 0.25
LATENCY_MS = {"baseline": 41, "variant": 53}


def dcg(grades):
    return sum(g / math.log2(i + 2) for i, g in enumerate(grades[:K]))


def ndcg(grades):
    ideal = dcg(sorted(grades, reverse=True))
    return dcg(grades) / ideal if ideal else 0.0


print(f"pre-registered: {METRIC} >= {MIN_DELTA:+.2f}, no query below {-MAX_REGRESSION:+.2f}")
rows = [(name, ndcg(base), ndcg(variant)) for name, base, variant in QUERIES]
deltas = [variant - base for _, base, variant in rows]

print(f"{'query':<18}{'baseline':>9}{'variant':>9}{'delta':>8}")
for (name, base, variant), delta in zip(rows, deltas):
    print(f"{name:<18}{base:>9.3f}{variant:>9.3f}{delta:>+8.3f}")

print()
print("peeking after each query (running mean delta):")
total = 0.0
for i, delta in enumerate(deltas, 1):
    total += delta
    running = total / i
    mark = "  <- above bar" if running >= MIN_DELTA else ""
    print(f"  after {i} {'query' if i == 1 else 'queries'}: {running:+.3f}{mark}")

mean_delta = statistics.mean(deltas)
se = statistics.stdev(deltas) / math.sqrt(len(deltas))
wins = sum(d > 0 for d in deltas)
losses = sum(d < 0 for d in deltas)
worst = min(deltas)

print()
print(f"mean baseline {statistics.mean(base for _, base, _ in rows):.3f}")
print(f"mean variant  {statistics.mean(variant for _, _, variant in rows):.3f}")
print(f"mean delta    {mean_delta:+.3f}  (se {se:.3f}: within one se of zero)")
print(f"wins {wins}  losses {losses}  ties {len(deltas) - wins - losses}  worst query {worst:+.3f}")
print(f"latency       {LATENCY_MS['baseline']}ms -> {LATENCY_MS['variant']}ms (recorded, not the decision metric)")

reasons = []
if mean_delta < MIN_DELTA:
    reasons.append(f"mean delta {mean_delta:+.3f} is below {MIN_DELTA:+.2f}")
if worst < -MAX_REGRESSION:
    reasons.append(f"worst query {worst:+.3f} is below {-MAX_REGRESSION:+.2f}")
verdict = "ship" if not reasons else "do-not-ship"
print()
print(f"verdict: {verdict}")
for reason in reasons:
    print("  -", reason)
print("  - stopping between query 2 and 5 would have shipped it: the metric was fixed in advance")

print()
print("recorded:", {
    "metric": METRIC,
    "n": len(deltas),
    "delta": round(mean_delta, 3),
    "worst": round(worst, 3),
    "verdict": verdict,
})""",
        "line_notes": [
            "dcg uses log2(rank + 1) - the rank is 1-based, so the enumerate index needs + 2.",
            "ndcg divides by the ideal ordering of the same grades, which makes queries with different maximum relevance comparable.",
            "The rule is printed before any score is computed: that is the pre-registration, in code order as well as in intent.",
            "deltas are paired per query; averaging unpaired scores would hide the fact that the same query got better or worse.",
            "The peeking loop prints the running mean - exactly the number a person would watch if they stopped when it looked good.",
            "se = stdev / sqrt(n) is the uncertainty of the mean; -0.012 with se 0.099 is indistinguishable from zero.",
            "The verdict uses only the pre-registered reasons; the latency is printed but is not allowed to change the decision.",
            "The recorded log keeps the negative numbers, including the worst query - a result is not a highlight reel.",
        ],
        "expected_output": """pre-registered: mean nDCG@3 >= +0.05, no query below -0.25
query              baseline  variant   delta
casual leave          1.000    0.950  -0.050
meal cap              0.620    1.000  +0.380
lost laptop           0.950    1.000  +0.050
expense deadline      1.000    1.000  +0.000
parental leave        1.000    0.950  -0.050
laptop replacement    1.000    0.620  -0.380
sick leave            0.670    1.000  +0.330
receipts              1.000    0.620  -0.380

peeking after each query (running mean delta):
  after 1 query: -0.050
  after 2 queries: +0.165  <- above bar
  after 3 queries: +0.127  <- above bar
  after 4 queries: +0.095  <- above bar
  after 5 queries: +0.066  <- above bar
  after 6 queries: -0.008
  after 7 queries: +0.040
  after 8 queries: -0.012

mean baseline 0.905
mean variant  0.893
mean delta    -0.012  (se 0.099: within one se of zero)
wins 3  losses 4  ties 1  worst query -0.380
latency       41ms -> 53ms (recorded, not the decision metric)

verdict: do-not-ship
  - mean delta -0.012 is below +0.05
  - worst query -0.380 is below -0.25
  - stopping between query 2 and 5 would have shipped it: the metric was fixed in advance

recorded: {'metric': 'mean nDCG@3', 'n': 8, 'delta': -0.012, 'worst': -0.38, 'verdict': 'do-not-ship'}""",
        "run_command": "python lesson.py",
        "debugging_case": (
            "A teammate reports that a reranker 'improves retrieval by 15%' and wants to ship it. Ask for "
            "the protocol before the number: which metric, on how many queries, against which baseline, "
            "and was the threshold chosen before or after? If the 15% comes from the best checkpoint of "
            "a running evaluation, the estimate is optimistic - the lesson shows the running mean at "
            "+0.165 after two queries and -0.012 at the end. Re-run on the full labelled set, paired per "
            "query, and report the spread: a mean gain with a standard error larger than the gain is not "
            "evidence. Then check the guardrail - one query regressed by 0.38 - and decide with the rule "
            "you wrote down first."
        ),
        "followups": [
            {
                "q": "Why pre-register the metric?",
                "a": "Because after seeing the results it is always possible to find a metric that looks good - worst case you pick the one favourable slice. Pre-registration fixes the decision rule before the outcome, so the result cannot choose its own test. It is the difference between a test and a story, and it is why the lesson prints the rule first.",
            },
            {
                "q": "Why report the standard error with the mean?",
                "a": "A mean of eight noisy queries can be -0.012 by chance; the standard error, 0.099 here, says how far the estimate might be from the truth. A mean without spread looks far more certain than it is. Report mean, se, wins/losses and the worst case so the reader can judge both the size and the reliability of the effect.",
            },
            {
                "q": "What is a guardrail metric?",
                "a": "A metric that must not get worse even if the primary metric improves - latency, error rate, the worst query. It encodes the product's constraints so a gain in one number cannot silently cost something else. In the lesson the guardrail is 'no query below -0.25'; the variant fails it with -0.38 even though the mean is only slightly negative.",
            },
            {
                "q": "Offline nDCG improved but users complain - why?",
                "a": "The labelled set may not represent real queries, the grades may not reflect usefulness, and the pipeline may be optimising the wrong stage - retrieval improved while the prompt or the UI still fails. Go back to real queries and error analysis before changing the metric; an offline metric is a proxy, and a proxy is only as good as its correlation with the thing you care about.",
            },
            {
                "q": "What makes a result reproducible?",
                "a": "The data and its version, the exact metric implementation, the code, the environment and any seed, plus the raw per-item numbers - not only the summary. Someone else must be able to re-run and get the same table. If the data cannot be shared, share the protocol and the per-query deltas so the analysis can still be checked.",
            },
        ],
        "spoken_answer": (
            "I treat research as a protocol, not a vibe. First the question and a hypothesis with a "
            "predicted outcome. Then, before running, the primary metric, the threshold and the "
            "guardrails, with a control on the same data. I run the smallest experiment that could "
            "disprove it, compare per item - paired - and report the mean, the standard error, wins and "
            "losses and the worst case. In the lesson the variant looked good early: the running mean was "
            "+0.165 after two queries. The final mean was -0.012 with a standard error of 0.099, and two "
            "queries regressed by 0.38, so the pre-registered rule said do not ship. I record the negative "
            "result with the raw numbers, and I decide by the rule, not by the last number I saw."
        ),
        "project_drill": [
            {
                "q": "tests/test_scoring_regressions.py keeps bugs found during an audit as tests. Why is that a research practice?",
                "a": "Each test pins a case that once scored wrong, so the negative result becomes a permanent, executable record instead of a paragraph in a notebook. It reproduces in every run and fails loudly if the bug returns. Research needs exactly that: a result that someone else can re-run and that does not depend on memory.",
            },
            {
                "q": "app/coach/content/answer_eval_set.py declares its pass condition in the docstring, and scripts/run_answer_set.py checks it. Why is that a good protocol?",
                "a": "The criterion - every correct answer must score above every wrong, keyword-dump and too-short answer - is fixed before any judge runs, and it is an ordering, not a mean that can hide a swapped pair. The script prints per-answer scores and a per-category summary instead of one aggregate, so a failure is localised. That is pre-registration and paired reporting in a real eval.",
            },
            {
                "q": "docs/TEST_RESULTS.md records the machine, the versions and '344 passed ... in 3440.61s'. What makes that credible?",
                "a": "Date, OS, CPU/RAM, Python and Node versions, the browser, the LLM configuration, the exact command and the raw output. A reader can decide whether it applies to their machine and can reproduce it. A bare 'all tests pass' is a claim; this is a measurement with its conditions attached.",
            },
            {
                "q": "README.md claims 566 topics and 3,159 scenarios. How do you check that instead of trusting it?",
                "a": "Recompute it from the code: len(TOPICS) is 566 and SCENARIO_QUESTIONS is 3159 - I ran that check before writing this. A number you can recompute is a measurement; one you cannot is a claim. The same rule applies to any README metric, which is why the honest ones name the command or the module that produces them.",
            },
            {
                "q": "Company research uses VERIFIED / REPORTED / PREDICTED labels. Why is that a research skill?",
                "a": "It separates evidence classes: a source URL, someone's report, and a prediction derived from the job description are not the same kind of claim, and the reader can see what each rests on. That is the same discipline as separating measured from estimated in an experiment - the label is the reproducibility information, and it prevents a prediction from being quoted later as a fact.",
            },
        ],
        "exercise": (
            "Run the code unchanged. Then reverse the order of the eight queries and show that the final "
            "mean is identical while the peeking trace changes - and explain which number is trustworthy. "
            "Finally raise MIN_DELTA to 0.2 and say what the verdict becomes and why that is not fraud."
        ),
        "common_errors": [
            "Choosing the metric after seeing the results",
            "Stopping when the running mean looks good",
            "Reporting only the mean, without spread or worst case",
            "Comparing unpaired averages from different query sets",
            "Hiding a negative result instead of recording it",
            "Treating a paper's abstract as its result"
        ],
        "modifications": [
            "Add a ninth query that the variant wins by 0.1 and see how much the mean moves - a lesson in noise.",
            "Compute a paired sign test from the wins/losses and compare it with the mean-based verdict.",
            "Change the guardrail to -0.5 and decide whether the verdict should change; justify it.",
            "Add a second metric (precision@1) and show it disagrees - then explain why the pre-registered one still decides."
        ],
        "challenge": (
            "Extend the harness to compute an exact sign test and a rough power estimate: how many queries "
            "would be needed to detect a +0.05 mean with the observed spread at 80% power? Then explain, "
            "in one paragraph, why the current eight-query experiment cannot distinguish 'no effect' from "
            "'small effect'."
        ),
        "interview": [
            {"q": "How do you compare two models fairly?", "company": "Amazon", "evidence": "COMMON PATTERN"},
            {"q": "Tell me about an experiment that failed and what you did with the result.", "company": "Microsoft", "evidence": "COMMON PATTERN"},
            {"q": "How do you read a paper before adopting its method?", "company": "Infosys", "evidence": "COMMON PATTERN"},
        ],
    },
}
