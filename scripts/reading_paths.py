"""Small, curated reading guide. All dates, credits and URLs come from eligible records."""
import math
import re
from collections import Counter
from html import escape

# Stable fragment, topic, question, editorial reading note, three issue-specific annotations.
GUIDES = [
    ('government', 'government', 'Who should be in charge of AI in government?',
     'Follow a policy from the campaign trail to the cabinet table. Which promises have a budget, who can put them into practice and who can intervene if something goes wrong?', [
        (164, 'Compare what Spanish parties promised voters about AI, from support for businesses to oversight of automated decisions.'),
        (165, 'Read the author’s own proposals alongside those promises. Access to AI and the distribution of its benefits are two of his tests for a government programme.'),
        (166, 'Compare five ways to organise the work across the EU. Look for who sets priorities, who controls resources and who can step in.')]),
    ('public-services', 'practice', 'What should a public agency put in place before introducing AI?',
     'Start with a request from a citizen. Trace the records needed to answer it, the point at which a person should take over and the skills staff need to do that well.', [
        (84, 'A Chilean consular service for women facing violence abroad illustrates the distinction between routine enquiries and cases that need specialist help.'),
        (104, 'A building permit enquiry shows why a chatbot needs secure access to planning, finance and land registry records.'),
        (134, 'Drawing on the experience of Galapagar, a deputy mayor considers how to audit data, train staff and establish oversight.')]),
    ('election-claims', 'democracy', 'How can election teams check a disputed claim before responding?',
     'A genuine recording can mislead when it is stripped of context. These essays look at what circulated during elections and how to check both the material and the story attached to it.', [
        (102, 'Look back at reported incidents across 50 countries during the 2024 elections and the lessons drawn for campaigns.'),
        (111, 'Five checks help readers compare sources, spot framing and test the strongest objection to a claim.'),
        (130, 'Cases from Chile and Argentina show how authentic material taken out of context circulated alongside manipulated videos.')]),
    ('sovereignty', 'sovereignty', 'What does a country need to control to make its own AI decisions?',
     'A large investment announcement tells us little about who will be able to use the infrastructure. Follow the argument from the cost of computing to the choices a country can still make if a supplier withdraws.', [
        (70, 'Revisit the initial plans for Stargate. The figures discussed here were projections at the time of the announcement.'),
        (99, 'Read a supercomputing specialist’s case for investing in scientific talent and international cooperation alongside hardware.'),
        (155, 'Apply five tests of sovereignty covering electricity, computing power, oversight, models and people, and the ability to finance decisions in time.')]),
    ('work', 'work', 'Who benefits when AI changes the work people do?',
     'The same change can save time for an experienced employee and remove a task through which a new recruit used to learn. Who gets the time saved, and who gains experience?', [
        (31, 'Consider which professions should work together to supervise the systems they use.'),
        (103, 'Preliminary US evidence on junior hiring prompts a closer look at how new entrants could gain experience.'),
        (132, 'Explore proposals for using tax receipts or revenue from AI infrastructure to share the benefits of shorter working lives.')]),
    ('judgement', 'learning', 'How can people use AI without giving up independent judgement?',
     'If a student or colleague can produce a polished answer in minutes, what would show that they understand it? Read these perspectives from the classroom, the organisation and the individual desk.', [
        (114, 'A teacher’s role comes into focus through the questions pupils learn to ask and the curiosity they retain.'),
        (126, 'Consider why universities and employers may have to rethink their working practices to make use of new tools.'),
        (162, 'Try turning the questions back on yourself. What would count as better work, and how would you recognise it?')]),
    ('campaigns', 'democracy', 'What can a simulated election campaign teach us about AI?',
     'Follow an experiment from a fictional party to a classroom exercise. The setting and participants changed between rounds, so the comparison also raises questions about how to evaluate the tools.', [
        (28, 'Start with the choices involved in inventing a party, from its values and policies to its visual identity.'),
        (29, 'See how a fictional candidate’s biography shaped a campaign speech and an imagined interview.'),
        (86, 'A year later, students tried a related exercise in a US setting. Read their reflections on where human judgement mattered.')]),
    ('citizen-voices', 'democracy', 'Can AI help governments listen to citizens?',
     'Fernanda Cuzme argues that AI can help officials analyse many conversations at once. A satisfaction score alone cannot explain why someone is unhappy. Listening also means recognising when a person wants to be heard without being persuaded.', [
        (160, 'Follow a conversation in which a campaign worker listens to a voter who supports the other candidate and respects her decision.'),
        (143, 'Can a simulated political debate tell us how real citizens will respond?'),
        (53, 'Explore an early test of voice conversations with ChatGPT in political communication.')]),
    ('productivity', 'work', 'Who should benefit from AI-driven productivity gains?',
     'Fernando Nieto Lobato asks how all fifteen people could live better if one person could do the work of fifteen. He proposes debating whether some of the wealth generated by AI could fund a universal basic income.', [
        (168, 'What happens to pensions if company profits rise while social security contributions fall?'),
        (128, 'See how a political comic was made in three hours with an AI agent.'),
        (163, 'Consider how to work with systems that can outperform people on some tasks and still make surprising mistakes.')]),
    ('science', 'futures', 'How can governments get scientific breakthroughs to patients sooner?',
     'Fernando Nieto Lobato argues that time saved in the laboratory can be lost on the way to the consulting room. He asks what it would take for patients with rare diseases and their doctors to use research tools through public healthcare.', [
        (169, 'Read about a patient who used AI to map her metastases before discussing a biopsy with her doctors.'),
        (159, 'Trace the growing role of AI in scientific research in the 2026 State of AI Report.'),
        (139, 'See how AI companies are entering healthcare through clinical management and medical documentation.')]),
    ('uncertainty', 'futures', 'How can governments plan when the pace of AI progress is uncertain?',
     'Test a decision against several possible futures. Which commitments would still make sense across them, and what evidence would justify a change of course?', [
        (133, 'Compare three scenarios for 2030, from a plateau in capability to rapid acceleration. The scenarios explore possibilities rather than predict an outcome.'),
        (137, 'Examine two decisions that governments face under different scenarios, preparing for new capabilities and widening access.'),
        (138, 'Look at how to make commitments in stages and identify signals that a policy needs to change.')])
]


PASSAGES = {
    160: ('listening-to-citizens', 'Listening to a voter who disagrees'),
    168: ('what-do-we-do-at-ten-oclock-on-monday-morning', 'Who gets the time saved?'),
    169: ('and-in-2027', 'From the laboratory to the consulting room'),
}


def guides_for(records):
    available = {r['issue_number']: r for r in records}
    return [(slug, topic, question, note, [(available[n], text) for n, text in entries])
            for slug, topic, question, note, entries in GUIDES
            if all(n in available for n, _ in entries)]


def render_guides(groups, url, date_label, author_label):
    e = escape
    index, sections = [], []
    for pos, (slug, topic, question, note, entries) in enumerate(groups, 1):
        index.append(f'<a class="topic-row" href="#{slug}"><strong>{e(question)}</strong><span aria-hidden="true">{pos:02d} ↓</span></a>')
        cards = []
        for r, text in entries:
            date = r['original_date']
            passage = ''
            if r['issue_number'] in PASSAGES:
                fragment, label = PASSAGES[r['issue_number']]
                passage = f'<p><a href="{url(r["route"])}#{fragment}">{e(label)} →</a></p>'
            cards.append(f"""<article class="essay-card">
<div class="topic-label">Issue {r['id']} · <time datetime="{date}">{date_label(date)}</time></div>
<h3><a href="{url(r['route'])}">{e(r['title'])}</a></h3>
<div class="meta"><span class="card-author">{e(author_label(r))}</span></div>
<p>{e(text)}</p>{passage}<a class="text-link" href="{e(r['original_url'])}" hreflang="es">Spanish original <span aria-hidden="true">↗</span></a></article>""")
        sections.append(f"""<section aria-labelledby="{slug}"><div class="section-heading"><div>
<p class="eyebrow">Question {pos:02d}</p><h2 id="{slug}" tabindex="-1">{e(question)}</h2></div></div>
<p class="summary" style="max-width:70ch">{e(note)}</p><div class="essay-grid">{''.join(cards)}</div>
<a class="text-link" href="#questions">All questions ↑</a></section>""")
    return f"""<header class="page-heading"><p class="eyebrow">English archive · Reading guide</p>
<h1 id="questions" tabindex="-1">Start with a question.</h1>
<p class="dek">Each question brings together three essays from the Spanish newsletter estrategIA. Follow the titles to read them in English. Dates refer to the Spanish originals.</p></header>
<nav class="topics-list" aria-label="Choose a question">{''.join(index)}</nav>
<p class="history-note">The notes below connect essays written at different points in time. Examples, forecasts and policy proposals reflect what each author knew when the essay appeared. Check the original sources before relying on them for a decision today.</p>
{''.join(sections)}<p class="history-note"><a href="{url('essays/')}">Browse all essays</a> · <a href="{url('topics/')}">Explore topics</a></p>"""


# Connections across years that vocabulary alone misses. Order does not imply
# endorsement or an update. Fiction stays within its own series and retrospectives.
THREADS = (
    (160,143,53,112), (157,64,126,139), (154,134,110), (136,26,112),
    (125,78,60), (109,74,99), (95,94,97), (92,62,131), (71,38,163),
    (68,91,133), (61,12,116), (58,29,150), (52,54,102), (21,80,101),
    (19,50,114), (7,16,128), (5,17,120), (4,39,127), (2,6,123),
    (167,161,85), (166,106,136), (138,137,119), (86,30,28),
    (152,148,145,144), (48,41,46), (135,115,101,80), (155,99,70),
    (164,36,22), (1,111,130), (131,75,73), (162,38,126),
)


def recommendations(records, groups):
    """Use common reading paths first, then distinctive terms and shared topics."""
    siblings = {}
    for *_, entries in groups:
        for r, _ in entries:
            siblings[r['id']] = {x['id'] for x, _ in entries}
    vectors, frequency = {}, Counter()
    for r in records:
        words = re.findall(r"[a-z]{4,}", (r['title']+' '+r['description']+' '+r['search_text']).lower())
        counts = Counter(words)
        counts.update(re.findall(r"[a-z]{4,}", ((r['title']+' ')*5+(r['description']+' ')*3).lower()))
        vectors[r['id']] = counts
        frequency.update(counts.keys())
    for key, counts in vectors.items():
        v = {w:(1+math.log(n))*math.log((1+len(records))/(1+frequency[w]))
             for w,n in counts.items() if 1 < frequency[w] <= len(records)*.4}
        norm = math.sqrt(sum(x*x for x in v.values())) or 1
        vectors[key] = {w:x/norm for w,x in v.items()}
    ranked = {}
    for r in records:
        a = vectors[r['id']]
        peers = {n for thread in THREADS if r['issue_number'] in thread for n in thread}
        def score(x):
            b = vectors[x['id']]
            sim = sum(weight*b.get(w,0) for w,weight in a.items())
            same_kind = ((r.get('genre') == 'fiction') == (x.get('genre') == 'fiction'))
            return (x['id'] in siblings.get(r['id'], ()), same_kind or r['issue_number'] in (48,152),
                    x['issue_number'] in peers, sim + .025*len(set(x['topics']) & set(r['topics']))
                    + .03*(x['topics'][0] == r['topics'][0]))
        ranked[r['id']] = sorted((x for x in records if x['id'] != r['id']), key=score, reverse=True)[:3]
    return ranked
