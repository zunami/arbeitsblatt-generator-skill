"""Bounded morphology/check helpers for structured VS4 German tasks.
Not a parser, not a general grammar grader. Semantic checks remain manual.
"""

CASES = (1, 2, 3, 4)
GENDERS = ('m', 'f', 'n', 'pl')
# order: m, f, n, pl; cases: Nominativ, Genitiv, Dativ, Akkusativ
ARTICLES = {
    'def': (('der','die','das','die'), ('des','der','des','der'),
            ('dem','der','dem','den'), ('den','die','das','die')),
    'ein': (('ein','eine','ein',None), ('eines','einer','eines',None),
            ('einem','einer','einem',None), ('einen','eine','ein',None)),
}
ENDINGS = {
    'def': (('e','e','e','en'), ('en','en','en','en'),
            ('en','en','en','en'), ('en','e','e','en')),
    'ein': (('er','e','es',None), ('en','en','en',None),
            ('en','en','en',None), ('en','e','es',None)),
}
# Only known regular/explicitly mapped stems; do not guess unusual forms.
STEMS = {a: a for a in ('neu','klein','laut','leise','rot','frisch','kalt',
                         'weich','schnell','ruhig','freundlich','hell','dunkel',
                         'schwer','leicht','bunt','warm','lang','breit','alt',
                         'schmal','sauber','trocken','rund','stark','jung',
                         'mutig','lustig','interessant','spannend')}
STEMS.update({'leise':'leis','dunkel':'dunkl','hoch':'hoh','teuer':'teur',
              'sauer':'saur'})


def adjective(lemma, article_kind, case, gender):
    """Return article and positive attributive adjective from explicit features."""
    if type(case) is not int or case not in CASES or gender not in GENDERS:
        raise ValueError('unsupported case/gender')
    if article_kind not in ARTICLES or lemma not in STEMS:
        raise ValueError('unsupported article type or adjective; review manually')
    c,g = case-1,GENDERS.index(gender)
    art,ending = ARTICLES[article_kind][c][g], ENDINGS[article_kind][c][g]
    if art is None:
        raise ValueError('ein has no indefinite plural')
    return art, STEMS[lemma]+ending


def question_word(case, human=True):
    """For a simple nominal target, not a prepositional/idiomatic phrase."""
    if type(case) is not int or case not in CASES:
        raise ValueError('unsupported case')
    return {1:'Wer' if human else 'Was', 2:'Wessen', 3:'Wem',
            4:'Wen' if human else 'Was'}[case]


def pronoun(members, sentence_initial=True):
    """members: explicit persons: ich, du, er, sie, es (singular tokens).
    A conjunction containing the speaker outranks the addressee; otherwise 3pl.
    No honorific Sie or collective singular inference.
    """
    if not isinstance(members,(list,tuple)) or not members or any(
            m not in ('ich','du','er','sie','es') for m in members):
        raise ValueError('supply explicit supported persons')
    if len(members)==1:
        ans=members[0]
    elif 'ich' in members:
        ans='wir'
    elif 'du' in members:
        ans='ihr'
    else:
        ans='sie'
    return ans.capitalize() if sentence_initial else ans


def punctuation(intent):
    """Given independently established unambiguous sentence intention."""
    if intent not in ('aussage','frage','ruf'):
        raise ValueError('ambiguous or unsupported sentence intention')
    return {'aussage':'.','frage':'?','ruf':'!'}[intent]


# Small explicit paradigms for synthetic checks, not a general conjugator.
VERBS_3SG = {
    'suchen': ('sucht','suchte','hat','gesucht','suchen'),
    'springen': ('springt','sprang','ist','gesprungen','springen'),
    'finden': ('findet','fand','hat','gefunden','finden'),
    'aufmachen': ('macht','machte','hat','aufgemacht','aufmachen'),
}


def tense_sentence(subject, middle, verb, tense):
    """Controlled main clause, 3rd person singular, given subject/middle field.
    'springen' is supported for a motion-event context with sein only.
    """
    if verb not in VERBS_3SG or tense not in ('Praesens','Praeteritum','Perfekt','Futur'):
        raise ValueError('outside supported model; solve and check manually')
    if not subject.strip() or not middle.strip():
        raise ValueError('subject and middle field required')
    pres,past,aux,part,inf = VERBS_3SG[verb]
    tail = ' auf' if verb=='aufmachen' else ''
    if tense=='Praesens': return f'{subject} {pres} {middle}{tail}.'
    if tense=='Praeteritum': return f'{subject} {past} {middle}{tail}.'
    if tense=='Perfekt': return f'{subject} {aux} {middle} {part}.'
    return f'{subject} wird {middle} {inf}.'
