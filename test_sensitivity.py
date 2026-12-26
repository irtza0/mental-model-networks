import unittest
from sensitivity import deletions

class DeletionTests(unittest.TestCase):
    def test_unique_and_non_destructive(self):
        graphs = [{('a','b'),('b','a')},{('a','b')}]
        trials = list(deletions(graphs))
        self.assertEqual(len(trials),3)
        self.assertEqual(len({(i,e) for i,e,_ in trials}),3)
        self.assertEqual(len(graphs[0]),2)
        for i,e,changed in trials:
            self.assertEqual(graphs[i]-changed[i],{e})
            self.assertEqual(changed[1-i],graphs[1-i])

    def test_empty(self):
        self.assertEqual(list(deletions([set()])),[])
