# Eval Questions — Neighbourhood Tool Library Assistant

A fixed set of test questions, answered and recorded after every meaningful change to the `/api/ask` endpoint. Re-run the _same_ questions each time rather than swapping them out, so the before/after comparison is real — this is the same instinct as writing a test before the code it tests, applied to output that isn't a simple assert.

This file is filled in for real in Day 2's sprint (Task 6). What follows is the shape to fill in, not pre-written content. Run the questions with `server/scratch/run_evals.py` (also written in Day 2 Task 6).

## Question set

<!-- 6 to 8 questions. Include at least:
     - three about the tool catalogue (tools.py can answer them);
     - one asking when a tool that's out on loan is due back (needs loans.py:
       Day 3's retrieval can't answer it, Day 4's tool call can);
     - one that's ambiguous;
     - one that's out of scope entirely (Day 3 uses it to test the no-match case).
     Write "Good answer looks like" BEFORE running anything. -->

1. **Q:**
   What can I use to put some screws in?
   **Good answer looks like:**

2. **Q:**
   What can I use to fix clothes
   **Good answer looks like:**

3. **Q:**
   What can i use for painting?
   **Good answer looks like:**

4. **Q:**
   When is the pressure washer due back?
   **Good answer looks like:**

5. **Q:**
   I need something to help me get on the roof of the house?
   **Good answer looks like:**

6. **Q:**
   I want something that I can eat.
   **Good answer looks like:**

7. **Q:** (optional)
   **Good answer looks like:**

8. **Q:** (optional)
   **Good answer looks like:**

## Run log

Every run starts with the same header line, so you always know which version of the code produced it:

`Run on <date> · commit <git rev-parse --short HEAD> · temperature <t>, top_p <p>`

Then, for each question: the answer, and a verdict of `good`, `vague`, `wrong` or `honest-unknown` (one line of reason for every `wrong`). From Day 3 on, also say whether it's **better, worse or the same** as the previous run, naming the fact that changed.

### Day 2 — baseline (ungrounded)

EXAMPLE: {
"answer": "I can't check our current stock or tool availability. Please ask a volunteer at the library—they can look up what drills we have and whether one is free to borrow right now."
}

1. {
   "answer": "You can use a cordless drill/driver or a manual screwdriver for most screws; an impact driver is handy for larger or tougher fasteners. We usually have a few of each in the library, but I can’t check current stock. Ask a volunteer on your next visit and they’ll point you to the right tool."
   }

2. "We have sewing machines, hand‑sewing kits, fabric scissors, seam rippers and measuring tapes that are perfect for mending clothes. I can’t check which of those are currently on the shelf, so you might want to ask a volunteer when you visit. Happy stitching!"

3. We usually have brushes, rollers, trays, drop cloths and sometimes a paint sprayer, but I can’t check what’s in stock right now. The best thing is to pop in during opening hours and ask a volunteer to show you what’s available.

4. "I can't check individual loan records or due dates. Please ask a volunteer at the library—they can look up your account and let you know when the pressure washer is due back."

5. "We don't have ladders or roof-access equipment in the library because of safety and insurance restrictions. For working on a roof, you'll need to hire a proper roof ladder or scaffolding from a commercial hire shop. If you're doing gutter work from the ground, we do have extendable gutter-cleaning poles you can borrow."

6. We only lend out tools and equipment, so we don't have any food or edible items available. You might want to check out the community fridge at the community centre or the local food bank for that kind of support. Is there a gardening or kitchen tool you're looking for to help prepare food?

### Day 3 — grounded (RAG)

### Day 4 — tool-augmented

### Day 5 — hardened
