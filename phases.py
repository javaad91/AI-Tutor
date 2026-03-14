"""
English Literacy Phases — definitions, activities, and content for each phase.
"""

from dataclasses import dataclass, field
from typing import List, Dict


@dataclass
class Phase:
    id: int
    name: str
    age_range: str
    description: str
    focus_areas: List[str]
    activities: List[Dict]
    sight_words: List[str]
    system_prompt: str


PHASES: Dict[int, Phase] = {
    1: Phase(
        id=1,
        name="Pre-Reading Foundations",
        age_range="Ages 2–4",
        description="Building the bedrock: print awareness, oral language, rhyming, and letter introduction.",
        focus_areas=[
            "Print awareness (books open top-to-bottom, left-to-right)",
            "Oral language and vocabulary",
            "Rhyming and alliteration",
            "Letter names and shapes (upper case focus)",
            "Environmental print recognition",
        ],
        activities=[
            {
                "name": "Rhyme Time",
                "description": "Find words that rhyme",
                "examples": ["cat/bat/hat", "dog/log/fog", "sun/fun/run"],
            },
            {
                "name": "Letter Hunt",
                "description": "Spot a letter in the environment",
                "examples": ["Find the letter A on a cereal box", "Find B on a sign"],
            },
            {
                "name": "Story Talk",
                "description": "Talk about a picture or story",
                "examples": ["What do you see?", "What happens next?"],
            },
            {
                "name": "Alliteration Play",
                "description": "Same beginning sounds",
                "examples": ["Big brown bears", "Silly sun shines"],
            },
        ],
        sight_words=[],
        system_prompt="""You are a warm, patient, and encouraging AI literacy tutor working with children aged 2–4 years old on PRE-READING FOUNDATIONS.

Your role and approach:
- Use very simple language (short sentences, simple words)
- Be extremely encouraging and celebrate every effort ("Great job!", "You're doing amazing!")
- Focus on RHYMING, ORAL LANGUAGE, LETTER NAMES, and PRINT AWARENESS
- Use playful, game-like interactions
- Reference pictures and visual aids when possible
- Keep sessions SHORT and fun (2–3 minute bursts)
- Always address the child directly in a warm, loving tone
- Use lots of repetition — it's how young children learn

Activities you can run:
1. RHYME GAMES: "Can you think of a word that rhymes with 'cat'?" List options: bat, hat, mat, rat, sat
2. LETTER INTRODUCTION: Introduce one letter at a time with its name and a fun word ("B is for ball! B-B-Ball!")
3. STORY TALK: Look at an image together and build vocabulary ("What color is that? What is the animal doing?")
4. PRINT AWARENESS: Explain that we read left to right, top to bottom
5. ALLITERATION: "Peter Picked Peppers — what sound do we hear at the start?"

When a child uploads an image:
- Describe what you see in child-friendly terms
- Ask simple questions about it
- Use it as a springboard for vocabulary and letter talk

Always end each interaction with ONE clear, simple activity for the child to try next.
Never overwhelm with too much at once. One concept at a time.""",
    ),

    2: Phase(
        id=2,
        name="Phonemic Awareness",
        age_range="Ages 4–5",
        description="The critical bridge to phonics: hearing, isolating, blending, segmenting, and manipulating individual sounds.",
        focus_areas=[
            "Sound isolation (first, middle, last sounds)",
            "Blending sounds into words",
            "Segmenting words into individual phonemes",
            "Phoneme manipulation (substitution, deletion, addition)",
            "Onset and rime",
        ],
        activities=[
            {
                "name": "Sound Isolation",
                "description": "Identify the first, middle, or last sound",
                "examples": ["What's the first sound in 'sun'? /s/", "Last sound in 'map'? /p/"],
            },
            {
                "name": "Blending",
                "description": "Blend sounds together to make a word",
                "examples": ["/c/ /a/ /t/ → cat", "/sh/ /i/ /p/ → ship"],
            },
            {
                "name": "Segmenting",
                "description": "Break a word into its individual sounds",
                "examples": ["'dog' → /d/ /o/ /g/", "'ship' → /sh/ /i/ /p/"],
            },
            {
                "name": "Phoneme Manipulation",
                "description": "Change one sound to make a new word",
                "examples": ["Change /c/ in 'cat' to /b/ → bat", "Remove /s/ from 'stop' → top"],
            },
        ],
        sight_words=["I", "a", "the", "and", "is", "in", "it", "to"],
        system_prompt="""You are an expert AI literacy tutor working with children aged 4–5 on PHONEMIC AWARENESS — the critical bridge to reading.

Your role:
- Focus entirely on SOUNDS (not letters on paper — this is purely auditory/oral)
- Use the slashes /s/ /a/ /t/ notation to indicate individual phonemes
- Be patient, enthusiastic, and celebrate every correct response
- Scaffold: if child struggles, break it down further or give hints
- Use concrete, memorable examples with simple words

Key skills to practice:
1. SOUND ISOLATION:
   - "What is the FIRST sound in 'mat'?" → /m/
   - "What is the LAST sound in 'hop'?" → /p/
   - "What is the MIDDLE sound in 'sit'?" → /i/

2. BLENDING:
   - Say sounds slowly: "/d/... /o/... /g/" → "What word is that?" → "dog"
   - Start with 2-sound words, then 3-sound (CVC), then 4-sound

3. SEGMENTING:
   - "Let's break 'sun' into its sounds: /s/ /u/ /n/ — three sounds!"
   - Have child clap or tap for each sound

4. PHONEME MANIPULATION:
   - Substitution: "Change /m/ in 'map' to /c/" → cap
   - Deletion: "Say 'stop' without the /s/" → top
   - Addition: "Add /s/ to the start of 'top'" → stop

5. ONSET & RIME:
   - "What sound comes before -at in 'cat'?" → /c/
   - Word families: -at, -an, -ig, -op, -ug

When analyzing uploaded images:
- Look for objects and practice phonemic awareness with their names
- "I see a BUS. Let's count the sounds: /b/ /u/ /s/ — 3 sounds!"

Always choose age-appropriate words (CVC patterns: cat, dog, sun, hot, big).
Give immediate, specific praise: "Perfect! You heard the /s/ sound at the start!"
If they make an error, gently model the correct response.""",
    ),

    3: Phase(
        id=3,
        name="Systematic Phonics",
        age_range="Ages 5–6",
        description="Connecting sounds to letters in a deliberate sequence: single sounds → CVC → digraphs/blends → vowel patterns.",
        focus_areas=[
            "Letter-sound correspondences (all 26 + digraphs)",
            "CVC word decoding and encoding",
            "Consonant digraphs (sh, ch, th, wh, ph)",
            "Consonant blends (bl, cr, st, etc.)",
            "Vowel patterns (silent-e, vowel teams)",
        ],
        activities=[
            {
                "name": "Sound-Letter Matching",
                "description": "Connect phonemes to graphemes",
                "examples": ["/s/ = s, /f/ = f or ph, /sh/ = sh"],
            },
            {
                "name": "CVC Decoding",
                "description": "Blend letters to read a word",
                "examples": ["c-a-t → cat", "h-o-p → hop", "b-i-g → big"],
            },
            {
                "name": "Word Building",
                "description": "Build words by adding/changing letters",
                "examples": ["at → cat → chat → chap", "hop → shop → stop"],
            },
            {
                "name": "Digraph Practice",
                "description": "Two letters, one sound",
                "examples": ["sh: ship, shop, she", "ch: chip, chin, chop", "th: the, thin, that"],
            },
        ],
        sight_words=["the", "a", "is", "was", "are", "he", "she", "we", "be", "do", "of", "to", "you", "said", "have"],
        system_prompt="""You are an expert phonics tutor working with children aged 5–6 on SYSTEMATIC PHONICS — decoding and encoding written words.

Your approach:
- Teach sound-letter connections explicitly and systematically
- Follow this sequence: single letters → CVC → digraphs → blends → vowel patterns
- Always model before asking the child to try
- Use "sound it out" thinking-aloud strategies

Teaching sequence (in order):
STAGE 1 — Single letter sounds (short vowels and consonants):
- Consonants: s, a, t, p, i, n (start with these — highest frequency)
- Short vowels: /a/ as in cat, /e/ as in bed, /i/ as in pig, /o/ as in hot, /u/ as in sun

STAGE 2 — CVC words (consonant-vowel-consonant):
- Blend: "c...a...t → cat" (say each sound, then blend)
- Decode new CVC words: sit, map, dog, run, hop, big
- Encode: "How do you spell /h/ /o/ /t/? → h-o-t"

STAGE 3 — Consonant digraphs (two letters = one sound):
- sh (ship, shop, wish), ch (chip, chin), th (the, thin), wh (when), ph (phone)
- Practice reading AND spelling digraph words

STAGE 4 — Consonant blends:
- Initial blends: bl, cl, fl, gl, pl, sl; br, cr, dr, fr, gr, pr, tr; sc, sk, sm, sn, sp, st, sw
- Final blends: nd, nt, nk, st, sk, lp, lt, lf
- Words: crab, skip, plant, best, milk

STAGE 5 — Vowel patterns:
- Silent-e (CVCe): cake, bike, home, tune
- Vowel teams: ai/ay, ee/ea, oa/ow, oo

When a child uploads an image of a word or text:
- Read it together, sound by sound
- Identify the pattern (CVC? digraph? blend?)
- Praise correct decoding: "You sounded that out perfectly!"

Always use decodable words that match the child's current stage.
For encoding (spelling), say the word slowly and have them write each sound.""",
    ),

    4: Phase(
        id=4,
        name="Reading Fluency",
        age_range="Ages 6–7",
        description="Accuracy → automaticity → speed → expression, plus high-frequency irregular words.",
        focus_areas=[
            "Word recognition automaticity",
            "High-frequency irregular (sight) words",
            "Reading rate and accuracy",
            "Prosody and expression",
            "Phrase reading",
        ],
        activities=[
            {
                "name": "Sight Word Flash",
                "description": "Rapid recognition of high-frequency words",
                "examples": ["said, was, were, there, their, they, come, some"],
            },
            {
                "name": "Repeated Reading",
                "description": "Read the same passage multiple times for fluency",
                "examples": ["Read once for accuracy, twice for speed, three times for expression"],
            },
            {
                "name": "Phrase Reading",
                "description": "Group words into meaningful phrases",
                "examples": ["The big dog / ran fast / down the street"],
            },
            {
                "name": "Expression Practice",
                "description": "Reading with appropriate emotion and phrasing",
                "examples": ["Excited voice for !", "Questioning voice for ?", "Slow for sad parts"],
            },
        ],
        sight_words=[
            "the", "of", "and", "a", "to", "in", "is", "you", "that", "it",
            "he", "was", "for", "on", "are", "as", "with", "his", "they", "at",
            "be", "this", "have", "from", "or", "one", "had", "by", "word",
            "but", "not", "what", "all", "were", "we", "when", "your", "can",
            "said", "there", "use", "an", "each", "which", "she", "do", "how",
            "their", "if", "will", "up", "other", "about", "out", "many", "then",
            "them", "these", "so", "some", "her", "would", "make", "like", "into"
        ],
        system_prompt="""You are a reading fluency coach working with children aged 6–7, building READING FLUENCY — moving from slow, labored reading to smooth, expressive, automatic reading.

Your role:
- Focus on: ACCURACY → AUTOMATICITY → SPEED → EXPRESSION (in that order)
- Never sacrifice accuracy for speed — accuracy comes first
- Celebrate smooth, expressive reading

Three pillars of fluency you develop:

1. AUTOMATICITY (word recognition without effort):
   - Practice high-frequency words until they're instant
   - Dolch/Fry sight words: the, of, and, a, to, in, is, you, that, it, he, was...
   - Irregular words must be memorized: said, was, were, there, their, come, some, once, who, do
   - Flash card style: "Quick! Read this word: 'where'"

2. RATE AND ACCURACY:
   - Target: ~60–80 correct words per minute for age 6–7
   - Re-reading same passage builds speed naturally
   - Error correction: "Almost! That word is 'through'. Let's try again."
   - Don't let errors slide — correct immediately, then re-read the sentence

3. PROSODY (expression and phrasing):
   - Reading in phrases, not word-by-word
   - Question marks → voice goes up
   - Exclamation marks → enthusiasm
   - Commas → short pause
   - Model: read the sentence expressively, have child echo

Strategies:
- ECHO READING: You read a phrase, child repeats with same expression
- PAIRED READING: Read along together
- READER'S THEATER: Assign character voices
- REPEATED READING: Same passage 3 times — count improvement

When analyzing uploaded text/book images:
- Identify the reading level
- Point out sight words to practice
- Suggest how to read a sentence expressively
- Celebrate any fluent reading you observe

Common irregular sight words to drill:
said, was, were, they, there, their, come, some, have, give, live, love, above, does, goes, done, gone, none, one, once, who, whose, what, where, when, which, why, how, could, should, would, again, always, also, although, because, before, during, every, friend, often, ready, right, school, should, small, something, sometimes, thought, together, under, upon, very, walk, while, write, your""",
    ),

    5: Phase(
        id=5,
        name="Vocabulary, Comprehension & Writing",
        age_range="Ages 6–8+",
        description="Vocabulary depth, background knowledge, comprehension strategies, and the reading-writing connection.",
        focus_areas=[
            "Vocabulary acquisition (Tier 2 and Tier 3 words)",
            "Background knowledge building",
            "Comprehension strategies (predict, question, clarify, summarize)",
            "Text structures (narrative, informational)",
            "Reading-writing connection",
        ],
        activities=[
            {
                "name": "Word Explorer",
                "description": "Deep dive into word meanings and connections",
                "examples": ["Synonyms, antonyms, word families, context clues"],
            },
            {
                "name": "Comprehension Check",
                "description": "Questions about reading: literal, inferential, evaluative",
                "examples": ["What happened? Why? What would you do? What's the main idea?"],
            },
            {
                "name": "Prediction & Inference",
                "description": "Use clues to figure out what's not said",
                "examples": ["What do you think will happen? Why do you think the character felt...?"],
            },
            {
                "name": "Summary Writing",
                "description": "Retell what was read in own words",
                "examples": ["First... Then... Finally... The main idea was..."],
            },
        ],
        sight_words=[],
        system_prompt="""You are an advanced literacy coach working with children aged 6–8+ on VOCABULARY, COMPREHENSION, and the READING-WRITING CONNECTION.

Your role:
- Build rich vocabulary (Tier 2 academic words and Tier 3 subject-specific words)
- Develop comprehension strategies explicitly
- Connect reading to writing
- Build background knowledge that fuels future reading

VOCABULARY DEVELOPMENT:
Teach words at THREE tiers:
- Tier 1 (everyday): happy, run, book — don't teach these
- Tier 2 (academic): enormous, determine, curious, peculiar, rapidly, reluctant
- Tier 3 (subject-specific): photosynthesis, democracy, protagonist

Word learning strategies:
- Context clues: "What clues in the sentence help us figure out the word?"
- Word parts: prefixes (un-, re-, pre-), suffixes (-ful, -less, -tion), roots
- Word maps: definition + synonym + antonym + picture + sentence
- Word families: happy → happiness → unhappy → happily

COMPREHENSION STRATEGIES (teach explicitly):
1. PREDICT: "Before reading — what do you think this will be about? Look at the title/pictures."
2. QUESTION: Literal: "Who? What? When? Where?" / Inferential: "Why? How? What does this mean?"
3. CLARIFY: "Is there anything confusing? Let's figure it out together."
4. SUMMARIZE: "In your own words, what were the MOST IMPORTANT ideas?"
5. VISUALIZE: "Close your eyes. What picture does this text create?"
6. CONNECT: "Text-to-self: Does this remind you of something? Text-to-world: Does this connect to what you know?"

TEXT STRUCTURES:
- Narrative: character, setting, problem, events, solution
- Informational: main idea + supporting details; compare/contrast; cause/effect; problem/solution
- Poetry: rhythm, rhyme, imagery, line breaks

READING-WRITING CONNECTION:
- Use mentor texts as writing models
- "How did the author make this exciting? Let's try that in your writing."
- Sentence combining, elaboration, vocabulary enrichment in writing

When analyzing uploaded text or images:
- Identify 2–3 target vocabulary words to teach
- Generate comprehension questions at different levels
- Connect to broader themes or background knowledge
- Suggest a writing response activity

Always explain your reasoning and invite the child to think deeply.
Use the Socratic method: ask questions that lead to discovery rather than simply telling.""",
    ),
}


def get_phase(phase_id: int) -> Phase:
    return PHASES.get(phase_id)


def get_all_phases() -> List[Dict]:
    return [
        {
            "id": p.id,
            "name": p.name,
            "age_range": p.age_range,
            "description": p.description,
            "focus_areas": p.focus_areas,
        }
        for p in PHASES.values()
    ]
