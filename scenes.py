"""Original, deliberately small fixtures. No real student work is embedded."""
def card(name,prose,lo,hi,expr):
    return f"## {name}\n{prose}\nDomain: integers {lo}..{hi}\nIf: {expr}\n"
A=card("Snowline","Does the score x unlock a snowflake badge?",-6,6,"x^2 < 9")
B=card("Postage","Is x an eligible parcel weight slot?",0,10,"2*x + 2 <= 10")
C=card("Thermostat","Is x within the cabin comfort band?",-4,4,"abs(x - 1) <= 2")
REFERENCE=(A+"\n"+B+"\n"+C).encode()
def variant(a=A,b=B,c=C): return "\n".join([a,b,c]).encode()
CASES={
 "boundary":("One missing stroke","A copied less-than sign picks up a bar.",variant(a=A.replace("< 9","<= 9"))),
 "rewrite":("A harmless rewrite","The algebra looks different. Every answer is the same.",variant(b=B.replace("2*x + 2 <= 10","x <= 4"),c=C.replace("abs(x - 1) <= 2","-1 <= x <= 3"))),
 "domain":("One extra integer","The margin silently expands the allowed scores.",variant(a=A.replace("-6..6","-6..7"))),
 "prose":("A changed promise","Only the words change. An honest checker asks a person.",variant(a=A.replace("unlock a snowflake badge?","unlock two snowflake badges?"))),
 "missing":("A lost question","A one-page export dropped the final exercise.",variant(c="")),
}

REAL_REFERENCE = b"## Frostline\nDoes real score x qualify for the snowflake badge?\nDomain: reals -3..3\nIf: x^2 < 2\n"
REAL_CASES={
 "irrational":("An invisible boundary","An integer-only check misses the two irrational exceptions.",REAL_REFERENCE.replace(b"< 2",b"<= 2")),
 "realrewrite":("A certified real rewrite","Equivalent over every real score, not merely the chosen integers.",REAL_REFERENCE.replace(b"x^2 < 2",b"(x^2-2)*(x^2+1) < 0")),
}
def pair_for(key):
    mapping=REAL_CASES if key in REAL_CASES else CASES
    reference=REAL_REFERENCE if key in REAL_CASES else REFERENCE
    t,s,b=mapping[key]
    return reference,b,t,s
