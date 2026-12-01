import unittest,json
from pathlib import Path
from subtitle_batch import source_identity,verify_source
C=json.loads((Path(__file__).resolve().parents[1]/'app/src/main/assets/catalog.json').read_text())
R={r['id']:r for r in C}
class IdentityTests(unittest.TestCase):
    def item(self,i,identity=None):
        return {'source_url':R[i]['url'],'source_identity':identity}
    def test_shared_course_requires_identity(self):
        with self.assertRaises(ValueError):verify_source(R[7],self.item(7),C)
    def test_wrong_video_same_course_rejected(self):
        with self.assertRaises(ValueError):verify_source(R[7],self.item(7,source_identity(R[5],C)),C)
    def test_exact_course_locator(self):
        self.assertEqual(verify_source(R[7],self.item(7,source_identity(R[7],C)),C)['position'],18)
    def test_split_risk_lectures(self):
        self.assertEqual(verify_source(R[3],self.item(3,source_identity(R[3],C)),C)['position'],7)
        self.assertEqual(verify_source(R[64],self.item(64,source_identity(R[64],C)),C)['position'],8)
        with self.assertRaises(ValueError):verify_source(R[3],self.item(3,source_identity(R[64],C)),C)
    def test_replacement_manufacturer_video_requires_exact_id(self):
        with self.assertRaises(ValueError):verify_source(R[34],self.item(34),C)
        self.assertEqual(verify_source(R[34],self.item(34,source_identity(R[34],C)),C)["video_id"],"aIXUni1uPrk")
        wrong={"source_url":"https://www.implantswiss.com/en/education/","source_identity":source_identity(R[34],C)}
        with self.assertRaises(ValueError):verify_source(R[34],wrong,C)
    def test_multiclip_rejected(self):
        import copy
        r=copy.deepcopy(R[3]);r['provider_locator']['videos']+=R[64]['provider_locator']['videos']
        with self.assertRaises(ValueError):verify_source(r,self.item(3,source_identity(r,C)),C)
    def test_shared_generic_page_rejected(self):
        with self.assertRaises(ValueError):verify_source(R[33],self.item(33),C)
    def test_direct_media_identity(self):
        with self.assertRaises(ValueError):verify_source(R[48],self.item(48,source_identity(R[49],C)),C)
        self.assertIn('media_url',verify_source(R[48],self.item(48,source_identity(R[48],C)),C))
    def test_embedded_video_identity(self):
        with self.assertRaises(ValueError):verify_source(R[15],self.item(15,source_identity(R[30],C)),C)
        self.assertEqual(verify_source(R[15],self.item(15,source_identity(R[15],C)),C)['video_id'],'5U2AF5_WGG4')
