import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from centro_masa import centro_masa_vivo, estado_banda

class Vivo(unittest.TestCase):
    def test_rebasada_parcial_vigente(self):
        self.assertEqual(estado_banda(50000,500,51441,"short"),"rebasada")
        self.assertEqual(estado_banda(51000,500,51441,"short"),"parcial")
        self.assertEqual(estado_banda(51500,500,51441,"short"),"vigente")
        self.assertEqual(estado_banda(51500,500,51441,"long"),"rebasada")
    def test_excluye_rebasadas_y_momento_vivo(self):
        filas=[
          {"banda_piso":50000,"lado":"short","restante_estimado_usd":100e6},
          {"banda_piso":52000,"lado":"short","restante_estimado_usd":10e6},
          {"banda_piso":47000,"lado":"long","restante_estimado_usd":10e6},
        ]
        v=centro_masa_vivo(filas,51441,500)
        self.assertEqual(v["arriba_shorts"]["masa_usd"],10e6)
        self.assertEqual(v["masa_excluida_rebasada_usd"]["arriba_shorts"],100e6)
        self.assertLess(v["neto"]["tiron_neto_usd"],0)
        self.assertEqual(filas[0]["estado_vs_precio_vivo"],"rebasada")
if __name__=="__main__": unittest.main()
