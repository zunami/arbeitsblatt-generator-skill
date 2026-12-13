import unittest
from deutsch_grammatik import adjective, question_word, pronoun, punctuation, tense_sentence

class GrammarTests(unittest.TestCase):
    def test_definite_matrix(self):
        expected = [
          [('der','kleine'),('die','kleine'),('das','kleine'),('die','kleinen')],
          [('des','kleinen'),('der','kleinen'),('des','kleinen'),('der','kleinen')],
          [('dem','kleinen'),('der','kleinen'),('dem','kleinen'),('den','kleinen')],
          [('den','kleinen'),('die','kleine'),('das','kleine'),('die','kleinen')]]
        self.assertEqual([[adjective('klein','def',c,g) for g in ('m','f','n','pl')] for c in range(1,5)],expected)
    def test_indefinite_matrix(self):
        expected = [
          [('ein','heller'),('eine','helle'),('ein','helles')],
          [('eines','hellen'),('einer','hellen'),('eines','hellen')],
          [('einem','hellen'),('einer','hellen'),('einem','hellen')],
          [('einen','hellen'),('eine','helle'),('ein','helles')]]
        self.assertEqual([[adjective('hell','ein',c,g) for g in ('m','f','n')] for c in range(1,5)],expected)
    def test_stem_variation(self):
        self.assertEqual(adjective('hoch','ein',1,'m'),('ein','hoher'))
        self.assertEqual(adjective('teuer','def',3,'f'),('der','teuren'))
        self.assertEqual(adjective('dunkel','def',1,'n'),('das','dunkle'))
        self.assertEqual(adjective('leise','def',1,'f'),('die','leise'))
    def test_reject_unsupported(self):
        for args in [('hell','ein',1,'pl'),('lila','def',1,'f'),('klein','none',1,'m'),('kleinen','def',1,'m')]:
            with self.assertRaises(ValueError): adjective(*args)
        with self.assertRaises(ValueError): question_word(5)
        with self.assertRaises(ValueError): pronoun([])
        with self.assertRaises(ValueError): punctuation('mehrdeutig')
        with self.assertRaises(ValueError): tense_sentence('Lina','im Hof','gehen','Perfekt')
    def test_case_questions(self):
        self.assertEqual([question_word(c) for c in range(1,5)], ['Wer','Wessen','Wem','Wen'])
        self.assertEqual([question_word(c,False) for c in range(1,5)], ['Was','Wessen','Wem','Was'])
    def test_persons(self):
        self.assertEqual(pronoun(['er','sie']),'Sie')
        self.assertEqual(pronoun(['er','du']),'Ihr')
        self.assertEqual(pronoun(['du','ich','er']),'Wir')
        self.assertEqual(pronoun(['es']),'Es')
        self.assertEqual(pronoun(['sie'],False),'sie')
    def test_punctuation(self):
        self.assertEqual([punctuation(i) for i in ('aussage','frage','ruf')], ['.','?','!'])
    def test_tenses(self):
        for tense,expected in [('Praesens','Lina findet den Ring.'),('Praeteritum','Lina fand den Ring.'),('Perfekt','Lina hat den Ring gefunden.'),('Futur','Lina wird den Ring finden.')]:
            self.assertEqual(tense_sentence('Lina','den Ring','finden',tense),expected)
        self.assertEqual(tense_sentence('Der Hund','ins Wasser','springen','Perfekt'),'Der Hund ist ins Wasser gesprungen.')
        self.assertEqual(tense_sentence('Das Kind','die Lade','aufmachen','Praesens'),'Das Kind macht die Lade auf.')
        self.assertEqual(tense_sentence('Das Kind','die Lade','aufmachen','Praeteritum'),'Das Kind machte die Lade auf.')
        self.assertEqual(tense_sentence('Das Kind','die Lade','aufmachen','Perfekt'),'Das Kind hat die Lade aufgemacht.')
        self.assertEqual(tense_sentence('Das Kind','die Lade','aufmachen','Futur'),'Das Kind wird die Lade aufmachen.')

if __name__=='__main__': unittest.main()
