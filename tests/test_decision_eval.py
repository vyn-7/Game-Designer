from itertools import product
import json
import pytest

from tools.decision_eval import inventory, grade, unique


def test_reject_corrupted_answers():
    for key, case in inventory().items():
        subset = {key: case}
        expected = case["expected"]
        assert grade(subset, {key: expected})[key]
        assert not grade(subset, {})[key]
        for bad in (expected[:-1], expected + [0], [True], list(map(float, expected))):
            assert not grade(subset, {key: bad})[key]
        for i in range(len(expected)):
            mutant = expected.copy()
            mutant[i] += 1
            assert not grade(subset, {key: mutant})[key]
    with pytest.raises(ValueError):
        json.loads('{"x":[1],"x":[2]}', object_pairs_hook=unique)
    with pytest.raises(ValueError):
        grade({}, {"invented": [1]})


def lab_keys():
    yield [t for t in [8,20,31] if any(p <= t < p+5 for p in [3,16,30])]
    stop = next(t for t in range(20) if t+4 > 6+3+2)
    yield [stop, 2*stop]
    danger = set(range(4,7)) | set(range(12,15))
    lit = set(range(5,9)) | set(range(11,13))
    yield [len(danger & lit), len(danger - lit)]
    costs = [(6*a, 2*(a+b)) for a,b in [(3,9),(4,1)]]
    yield [int(hide < risk) for risk,hide in costs] + [sum(map(min,costs))]
    starts = []
    for t in [5,24,45,71]:
        starts.append(max(t, starts[-1]+23) if starts else t)
    yield starts
    def overlap(x):
        return max(len(set(range(40,520+x)) & set(range(a,b))) for a,b in [(160,300),(310,710)])
    yield [overlap(0), next(x for x in range(200) if overlap(x)>=300)]
    quotas = [17*x for x in [5,3,2]]
    shares = [x//10 for x in quotas]
    for i in sorted(range(3), key=lambda i: -(quotas[i]%10))[:17-sum(shares)]:
        shares[i] += 1
    yield shares
    yield [int(6>n) for n in (8,6,5)]
    groups = [[(9,10),(2,10)],[(40,50),(1,10)]]
    yield [round(100*sum(a for a,b in g)/sum(b for a,b in g)) for g in groups] + [
        round(50*sum(a/b for a,b in g)) for g in groups]
    times = [min(r) for r in [[2,4],[11],[10]] if min(r)<=10]
    yield [len(times), sum(times)//2]
    finish = min(max(a+3,b+2) for a in range(4,13) for b in range(6,13) if a+3<=b or b+2<=a)
    yield [finish+1, finish-5]
    yield [min(t+17, ((t+5+7)//8)*8+6) for t in (0,4)]
    yield [int(not hold and audio and s<=240) for hold,audio,s in [(0,1,240),(1,1,120),(0,0,90),(0,1,245)]]
    yield [int(h<4 or r<3) for h,r in [(6,2),(4,3),(3,6)]]
    cost,flags = min((3*a+2*b+2*c+4*d,[a,b,c,d]) for a,b,c,d in product(range(2),repeat=4)
                     if (a or d) and (b or d) and c)
    yield flags+[cost]


def test_lab_oracles():
    cases = inventory()
    for i, answer in enumerate(lab_keys(),1):
        assert cases[f"B-LAB-{i:03}"]["expected"] == answer
