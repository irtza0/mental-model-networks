import unittest
from analyze import edge_set,jaccard,complete_link,consensus,pair_agreement

class Tests(unittest.TestCase):
    def test_jaccard(self):
        self.assertEqual(jaccard({("x","y")},{("x","y"),("y","z")}),.5)
        self.assertEqual(jaccard(set(),set()),1)
        self.assertEqual(jaccard({("x","y")},{("y","x")}),0)
    def test_alignment(self):
        self.assertEqual(edge_set({"edges":[["Prompt","AI model"]]}, {"prompt":"Question","ai model":"Model"}),{("Question","Model")})
    def test_complete_link(self):
        mat=[[1,.9,.5],[.9,1,.5],[.5,.5,1]]
        self.assertEqual(complete_link(mat,.8),[(0,1),(2,)])
        self.assertEqual(complete_link(mat,.4),[(0,1,2)])
        self.assertEqual(pair_agreement([(0,1),(2,)],["a","a","b"]),1)
    def test_consensus(self):
        self.assertEqual(consensus([{("a","b")},{("a","b")},{("b","c")}],(0,1,2)),{("a","b"):2/3})
if __name__ == "__main__":
    unittest.main()
