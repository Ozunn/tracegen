-- spike: paradigma aprire via BeschIta
resource ProbeAprire = open ParadigmsIta, BeschIta, SyntaxIta in {
  oper
    v = mkV (aprire_102 "aprire") ;
    cl = mkUtt (mkS (mkCl (mkNP thePl_Det (mkCN (mkN "sogno"))) (mkVP (mkV2 v) (mkNP aPl_Det (mkCN (mkA "nuovo") (mkCN (mkN "strada"))))))) ;
}
