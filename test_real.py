import unittest,random
from fractions import Fraction
from core import compare
def packet(expr,dom="-5..5",prose="A real predicate.",kind="reals"): return f"## Real\n{prose}\nDomain: {kind} {dom}\nIf: {expr}\n".encode()
def pair(a,b,dom="-5..5"): return compare(packet(a,dom),packet(b,dom))["questions"][0]
class ExactReal(unittest.TestCase):
 def test_strict_irrational_boundary(self):
  r=pair("x^2 < 2","x^2 <= 2");self.assertEqual(r["status"],"HOLD");self.assertEqual(r["witness"]["kind"],"algebraic");self.assertEqual(r["witness"]["root_coefficients_ascending"],[-2,0,1]);self.assertFalse(r["witness"]["before"]);self.assertTrue(r["witness"]["after"]);self.assertEqual(len(r["certificate"]["interior_roots"]),2)
 def test_same_under_positive_polynomial_factor(self):
  for a,b in [("(x-2)*(x+3) < 0","(x-2)*(x+3)*(x^2+1)<0"),("x^2 <= 2","2*x^2 <= 4"),("x^2 > 2","(x^2-2)^3 > 0"),("x^2 >= 0","0 <= 1"),("x^2 != 1","(x-1)*(x+1) != 0")]:
   self.assertEqual(pair(a,b)["status"],"CLEAR")
 def test_repeat_root_singular_point(self):
  r=pair("(x^2-2)^2 > 0","0 < 1");self.assertEqual(r["status"],"HOLD");self.assertEqual(r["witness"]["kind"],"algebraic");self.assertEqual(pair("(x-2)^2 > 0","1 > 0")["status"],"HOLD")
 def test_thin_interval(self):
  r=pair("0 < 1","(x*10000-1)*(x*10000-2)>0");self.assertEqual(r["status"],"HOLD");w=r["witness"];self.assertEqual(w["kind"],"rational");x=Fraction(w["x"]);self.assertTrue(Fraction(1,10000)<=x<=Fraction(2,10000))
 def test_endpoints(self):
  for a,b,dom,w in [("x > 0","x >= 0","0..2","0"),("x < 1","x <= 1","1..1","1"),("x < 1/3","x <= 1/3","-1/3..1/3","1/3")]:self.assertEqual(pair(a,b,dom)["witness"]["x"],w)
  self.assertEqual(pair("x^2 < 2","x^2 <= 2","-1..1")["status"],"CLEAR")
 def test_chains(self):
  self.assertEqual(pair("-1 < x^2 < 2","0 <= x^2 < 2")["status"],"CLEAR");self.assertEqual(pair("1 <= x*x <= 4","1 <= x*x < 4")["status"],"HOLD")
 def test_scope_unknowns_do_not_pass(self):
  for expr in ["abs(x)<=1","x/(x-1)>0","sin(x)>0","x**1000<1","x<0.01","True<x"]:self.assertEqual(pair(expr,expr)["status"],"HOLD")
  self.assertEqual(compare(packet("x>0"),packet("x>0",kind="integers"))["status"],"HOLD");self.assertEqual(compare(packet("x>0"),packet("x>0",dom="-6..5"))["status"],"HOLD");self.assertEqual(compare(packet("x>0"),packet("x>0",prose="Changed"))["status"],"HOLD")
 def test_certificate_strict_isolations(self):
  r=pair("(x^2-2)*(x-3)*(x+1)<0","x^2>3");roots=r["certificate"]["interior_roots"];self.assertGreaterEqual(len(roots),4);last=Fraction(-5)
  for q in roots:
   a,b=map(Fraction,q["isolation"]);self.assertLessEqual(last,a);self.assertLess(a,b);self.assertLess(b,Fraction(5));self.assertEqual(q["root_count"],1);last=b
 def test_random_positive_multiplier(self):
  rng=random.Random(291226)
  for _ in range(120):
   a,b,c=[rng.randint(-6,6) for j in range(3)];expr=f"({a})*x*x+({b})*x+({c})";strict=rng.choice(["<",">","<=",">=","!=","=="])
   self.assertEqual(pair(f"{expr} {strict} 0",f"({expr})*(x^2+1) {strict} 0")["status"],"CLEAR")
 def test_random_grid_never_false_clear(self):
  rng=random.Random(2026);pred=lambda x,a,b,c:a*x*x+b*x+c>0
  for _ in range(100):
   w=[rng.randint(-6,6) for j in range(6)];r=pair(f"({w[0]})*x^2+({w[1]})*x+({w[2]}) > 0",f"({w[3]})*x^2+({w[4]})*x+({w[5]}) > 0")
   if any(pred(Fraction(i,9),*w[:3])!=pred(Fraction(i,9),*w[3:]) for i in range(-45,46)):self.assertEqual(r["status"],"HOLD",w)
