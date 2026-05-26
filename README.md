## App Preview 

<img width="1280" height="832" alt="image" src="https://github.com/user-attachments/assets/8cec8011-f7cf-4d95-a6e5-afd58e096080" />
<img width="1280" height="832" alt="image" src="https://github.com/user-attachments/assets/9a75c9ab-982b-4142-8a06-3016f021a573" />
<img width="1280" height="832" alt="image" src="https://github.com/user-attachments/assets/19de23e7-d06b-4272-8c7f-4030d981d195" />
<img width="1280" height="832" alt="image" src="https://github.com/user-attachments/assets/32691155-8069-4090-b070-27484abf8a63" />
<img width="1280" height="832" alt="image" src="https://github.com/user-attachments/assets/5ad32aa7-c3b5-4754-9f9d-53ed8b2b2412" />














# Chat with Your Support Tickets

This isn't your regular document chatbot - it's built specifically for customer support teams who are drowning in tickets and need help figuring out what's actually urgent.

## What problem does this solve?

Let's be real: most support ticket systems suck at prioritization. They look for keywords like "urgent" or "ASAP" in the subject line and call it a day. Meanwhile, actual emergencies get buried because someone didn't use the magic words.

This app uses your PDFs and documents to understand:
- What customers are actually asking for (not just keyword matching)
- How urgent something really is (based on context, not just angry caps lock)
- What the best answer might be (based on similar tickets you've solved before)

## What's different about this one?

Most AI support tools are black boxes - they give you an answer and you have no idea why. This one shows its work:
- Tells you WHY it flagged something as critical
- Shows you which past tickets it's learning from
- Lets your team actually understand what's happening

Plus it's free to run (using Gemini/Groq APIs) so you can test it without dropping thousands on some enterprise software license.

## How we built this

### Part 1: Getting the right training data

You can't teach the system to understand support tickets if you don't have good examples. Here's what you need:

**Your own data:**
- Export a bunch of your past tickets (remove customer names and sensitive stuff)
- Just need the customer's message and how you eventually solved it
- More tickets = better results, but 500-1000 is a good start

**Public datasets to fill in the gaps:**
Since you probably don't have tickets for EVERY scenario, we use public datasets:
- Kaggle has a customer support dataset with 10,000+ tech support tickets already categorized
- Bitext/HuggingFace has pre-made question-answer pairs for common support stuff
- Zendesk and Salesforce publish benchmark data that's good for learning patterns

Why mix both? Your data teaches it about YOUR specific product. Public data teaches it general support patterns (like what an angry customer sounds like vs someone just asking a question).

### Part 2: Making it understand what's actually important

Instead of looking for "urgent" in the subject line like some caveman, we do this:

**Figure out what they want:**
The system reads the ticket and categorizes it - Billing question? Bug report? Can't log in? This part uses LLMs (like Gemini) but in "zero-shot" mode, which is fancy speak for "it figures it out without needing 10,000 labeled examples first."

**Decide how urgent it really is:**
We look for actual warning signs:
- "I'm about to cancel" = flag it immediately
- "The whole system is down" = critical
- "Small typo in the dashboard" = can wait

**Explain the decision:**
This is the important part - for every ticket it flags, it has to explain why. Like "Marked as Critical because they said 'production system down' and mentioned data loss." Your support team needs to trust this thing, and they won't if it's just making random guesses.

### Part 3: Helping agents find answers faster

Right now your agents probably waste time searching through old tickets or documentation. Here's how we fix that:

**Store your knowledge properly:**
Everything goes into a vector database (we use FAISS, but Pinecone or Milvus work too). This includes:
- Your documentation
- Past tickets that were solved well
- Any internal guides you have

**Find similar problems automatically:**
When a new ticket comes in:
1. Search the database for similar past issues
2. Pull up how you solved it before
3. Draft a suggested response
4. Agent reviews it and sends (or edits if needed)

This is that RAG thing everyone talks about - Retrieval Augmented Generation. Basically "look up the answer before making stuff up."

**Spot trends before they blow up:**
The system clusters tickets by topic every day. If suddenly 50 people are complaining about "Login Error 404," it sends an alert. Now you know there's probably a product issue, not just 50 individual problems.

### Part 4: Proving this actually helps

Because leadership wants to see numbers, not just cool tech:

**A/B testing:**
Half your team uses the system's suggestions, half doesn't. Then we compare:
- How long tickets take to resolve
- How often problems get fixed on first contact
- How many tickets get sent to the wrong team

**Track the money:**
We build a simple dashboard showing:
- Average handle time (how long each ticket takes)
- First contact resolution rate (did they fix it right away or did it bounce around?)
- Cost of misrouted tickets (when something goes to tier 2 that tier 1 could have handled)

The goal is to prove this saves time and money, not just be a cool toy.

## Getting started

### Step 1: Grab the files

Download everything from this project and stick it in a folder.

### Step 2: Set up Python

Same as before - virtual environment keeps things clean:

```bash
# Windows:
python -m venv venv
venv\Scripts\activate

# Mac/Linux:
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install everything

```bash
pip install -r requirements.txt
```

Takes a few minutes. Go make coffee.

### Step 4: Get your API key

Pick one of these free options:

#### Google Gemini - Best starting point

1. Go to [aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)
2. Sign in
3. Click "Create API Key"
4. Copy it (starts with "AI...")

Free tier: 15 questions/minute, 1500/day - plenty for testing

#### Groq - If you want speed

1. Go to [console.groq.com](https://console.groq.com/)
2. Sign up
3. Grab an API key (starts with "gsk_...")

30 requests/minute, super fast responses

#### HuggingFace - Backup plan

1. [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
2. Create a token (starts with "hf_...")

Slower but works if others fail

### Step 5: Prepare your data

This is the important part for support tickets:

**Option A: Use sample data (testing)**
- Download one of the public support ticket datasets
- Upload the CSV
- Good for seeing how it works

**Option B: Use your real tickets (production)**
- Export tickets from your support system
- Remove customer names, emails, sensitive info
- Keep the ticket description and resolution
- Convert to PDF or upload directly if your format is supported

### Step 6: Fire it up

```bash
streamlit run app.py
```

Browser opens to `localhost:8501`

### Step 7: Actually use it

1. Paste your API key in the sidebar
2. Pick which model you want
3. Upload your ticket data (PDFs or CSVs)
4. Click "Process documents"
5. Start asking questions like:
   - "Show me all critical billing issues from last month"
   - "What's the common pattern in login problems?"
   - "How did we solve ticket #12345 before?"
   - "Which tickets mention cancellation or refunds?"

## What data do you actually need?

### Your internal tickets (most important)

Export from your support system:
- Ticket ID
- Customer message/description
- Category (if you have it)
- Priority (if you have it)
- Resolution/solution
- Date

**Important:** Remove customer names, emails, company names, anything identifying. Keep the actual problem description and solution.

Start with 500-1000 tickets if you can. More is better, but you can test with less.

### Public datasets (for training)

If you don't have enough tickets yet, or want to improve accuracy, use these:

**Kaggle - Customer Support Ticket Dataset**
- 10,000+ tech support tickets
- Already categorized by type and priority
- Good for teaching the system what "urgent" looks like
- Download: Search "customer support tickets" on Kaggle

**Bitext Customer Support (on HuggingFace)**
- 27,000 question-answer pairs
- Covers common support scenarios
- Pre-labeled for intent
- Good for understanding customer frustration vs simple questions

**Zendesk/Salesforce benchmarks**
- Standard categories and urgency levels
- Helps with consistent labeling
- Available through their developer portals

### How to combine them

1. Start with public data to get the system working
2. Add your own tickets gradually
3. System learns general patterns from public data
4. Learns your specific product/issues from your data

Think of it like: Public data teaches it English, your data teaches it your dialect.

### Data format

The app works with:
- CSV files (most support systems can export this)
- Plain text files

Each ticket should be one "document" or one row with problem + solution in the same record.

When you ask about a support ticket, here's the flow:

1. Your question goes in
2. System remembers your previous questions (so you can say "show me more like that")
3. Your ticket data gets split into chunks (not randomly - at natural breaks)
4. These chunks go into a fast searchable database
5. System finds the most relevant past tickets
6. Sends those + your question to the AI
7. You get an answer with sources showing which tickets it looked at

### The technical bits explained simply

**Smart document splitting**
Instead of just chopping your tickets every 500 characters, it splits at natural boundaries. Like if a ticket has sections for "Problem Description," "Steps Taken," and "Resolution," it keeps those together. This is called semantic chunking.

**The search database**
FAISS is what Facebook built for searching through millions of items quickly. Your tickets get converted into number patterns (embeddings), and FAISS can find similar patterns instantly. First time takes a minute to process everything, then it saves so you don't wait again.

**Getting diverse results**
Uses something called MMR (terrible name, ignore it). Basically it makes sure when you search for "login problems," you don't get 8 copies of the exact same issue. It finds relevant stuff but keeps variety.

**Memory between questions**
The system remembers your whole conversation. So you can ask "Show me billing issues," then follow up with "Which ones were marked critical?" and it knows you're still talking about billing issues.

### Why this matters for support teams

**Old way:**
- Agent searches tickets by keyword
- Gets 500 results for "payment"
- Spends 10 minutes finding the right one
- Still might miss the best solution

**New way:**
- Agent describes the problem naturally
- System finds the 3-5 most similar past tickets
- Shows how those were resolved
- Agent can copy or adapt the solution

Saves probably 5-10 minutes per ticket.

## When stuff breaks

### Can't find modules

You forgot to turn on the virtual environment or didn't install stuff.

```bash
# Turn it on first (you'll see "venv" in your prompt)
# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate

# Then:
pip install -r requirements.txt
```

### API key doesn't work

- Check you copied the whole thing (no extra spaces)
- Make sure it's the right key for the model you picked
- Try making a new key
- Check if you hit your daily limit

### FAISS won't install

Annoying one. Try:

```bash
pip uninstall faiss-cpu
pip install faiss-cpu
```

Still broken?

```bash
pip install faiss-cpu --no-cache-dir
```

### Everything is slow

- Try smaller files first (under 50 pages)
- Use Groq instead - it's way faster
- Check your internet
- Large ticket exports take time to process - be patient the first time

### Out of memory

- Don't upload massive files all at once
- Process in batches (like 100-200 tickets at a time)
- Close other programs
- Restart the app

### Can't extract text from files

- If you're using scanned PDFs (just images), this won't work. Need actual text.
- Try a different file to make sure it's not the app
- CSV files should work fine for ticket exports

### "Rate limit" error

You're asking too many questions too fast. Wait a minute:
- Gemini: 15 per minute max
- Groq: 30 per minute max

### Results don't make sense

This usually means your data needs work:
- Are the tickets complete (problem + solution)?
- Did you remove too much while anonymizing?
- Try uploading some of the public datasets to test if the app works

### It's finding irrelevant tickets

Adjust the settings in the sidebar:
- Increase "k" to get more results
- Lower "lambda" to get more variety
- Check if your tickets have enough detail

## Proving this saves time and money

Because your CFO will ask "what's the ROI?"

### What to measure

**Before using the system:**
- Time to resolve average ticket (handle time)
- First contact resolution rate (fixed on first try vs bounced around)
- Number of misrouted tickets (sent to wrong team)
- Time spent searching for past solutions

**After using the system:**
- Same metrics
- Compare side by side

### How to test fairly

**A/B testing setup:**
- Group A: Agents use the system's suggestions
- Group B: Agents work normally
- Track both groups for 2-4 weeks
- Compare results

**What you'll probably see:**
- Faster resolution (5-10 minutes saved per ticket)
- Higher first-contact resolution (from 60% to 75-80%)
- Fewer escalations to senior agents
- Less time searching old tickets

### Quick math on savings

If you have 10 agents handling 50 tickets per day:
- Save 7 minutes per ticket = 58 hours per day
- At $25/hour (loaded cost) = $1,450 per day
- Over a year = $377,000+ saved

Plus fewer angry customers because urgent stuff gets handled faster.

### What to track in a dashboard

Build a simple spreadsheet or dashboard showing:
- Average handle time (trending down is good)
- FCR rate (trending up is good)
- Misrouted tickets (trending down is good)
- Agent satisfaction (do they actually like using it?)

Update weekly, show leadership monthly.

### The hidden benefits

Beyond time savings:
- New agents get up to speed faster (they can search past tickets)
- Knowledge doesn't walk out the door when someone quits
- You can spot product issues faster (cluster of similar tickets = bug)
- Less burned out agents (less frustrating searches)

There's some stuff you can adjust in the sidebar under "Advanced Settings". Most of the time you don't need to touch these, but here's what they do:

### How big should the chunks be?

**Breakpoint Threshold** (the slider from 80-99):
- Set it high (95-99): Bigger chunks, fewer pieces
- Set it low (80-90): Smaller chunks, more pieces
- Default is 95, which works fine for most stuff

### How much context to grab?

**k** (how many chunks to get back):
- Higher number = more context, but sometimes grabs less relevant stuff
- Lower number = focused but might miss things
- Default is 8

**fetch_k** (candidates to look at before picking):
- Should be bigger than k (like 2-5x bigger)
- Default is 25

**lambda** (how diverse the results should be):
- 0.0 = grab really different chunks
- 1.0 = grab similar chunks
- 0.5 = middle ground
- Default is 0.5

## Testing if this actually helps

### Test 1: Basic search

1. Upload a small batch of tickets (10-20)
2. Ask "Show me billing issues"
3. Check if the results make sense

Should take 10-30 seconds to process, then 2-5 seconds per question.

### Test 2: Finding patterns

1. Upload 50-100 tickets
2. Ask "What are the most common login problems?"
3. See if it groups similar issues together

It should cluster related tickets and show you the patterns.

### Test 3: Resolution lookup

1. Upload tickets that include solutions
2. Ask "How did we solve [specific problem]?"
3. Check if it finds the right resolution

Should pull up past tickets with similar problems and their solutions.

### Test 4: Urgency detection

1. Upload a mix of urgent and routine tickets
2. Ask "Which tickets mentioned system outages or data loss?"
3. See if it correctly identifies the critical ones

Should flag tickets with words like "down," "broken," "can't access," "losing money," etc.

### Test 5: Compare to keyword search

1. Search for "payment" using regular keyword search
2. Search using this system: "Customers who can't process credit cards"
3. Compare the results

The keyword search probably gives you 200 results. This should give you 5-10 actually relevant ones.

### What good results look like

- Processing: 10-30 seconds for typical batches
- Search speed: 2-5 seconds
- Relevance: Top 3 results should actually match what you asked
- Sources: Should show which tickets it looked at
- Explanations: Should tell you why it picked those tickets

