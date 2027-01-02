"""Extend the complete-family census by individual, dual-replayed state orbits."""
from collections import Counter
from conditional_verify import NEW_WORD
from order_six import targets
from order_six_followup import combined
import json
from pathlib import Path
from audit_rows import physical_maps,physical_play
from coverage_probe import selected_bodies
from coverage_account import account
from model import frames,group_actions,play,require,solved,step,undo
from positive import stickers32,convert
from run import parse

HERE=Path(__file__).resolve().parent
ROOT=HERE/'results'


def images(x):
    return {step(c,step(x,p)) for p,c in group_actions()}


def direct(queue=None):
    base=account()
    known=json.loads((ROOT/'symmetry-census.json').read_text())
    remaining=Counter({int(k):v for k,v in known['remaining_full_state_classes_by_stabilizer'].items()})
    _,selected=selected_bodies()
    selected.update(bytes.fromhex(e['body']) for e in
                    json.loads((ROOT/'neighbors-20261231/manifest.json').read_text())['certificates'])
    extra=Counter()
    require((ROOT/'solved-body.txt.gz').is_file(),'missing solved body')
    selected.update(x[24:] for x in images(solved))
    require(all(n==0 for k,n in remaining.items() if k>=8),'unresolved high-order row')
    # The only new conditional minimum has a separate body orbit. The
    # other two winners were already counted in the frozen catalogue.
    case,=[r for r in json.loads((HERE/'conditional_min_ties.json').read_text()) if not r['selected']]
    x=bytes.fromhex(case['state'])
    w=parse(NEW_WORD)
    goal=play(x,w)
    require(goal in frames and len(w)<=23,'conditional minimum replay')
    end=next(y for p in stickers32.frames() if convert.project(y:=step(stickers32.SOLVED,p))==goal)
    geo=physical_maps()
    physical=physical_play(end,undo(w),geo)
    require(convert.project(physical)==x and physical_play(physical,w,geo)==end,'physical replay')
    orbit=images(x)
    require(len(orbit)==288 and not {s[24:] for s in orbit}&selected,
            'conditional minimum overlap')
    extra[2]+=1
    # Each queued body has order six and every selected corner is fixed.
    # Complete families have no order-six body. The conditional minimum
    # is on an order-two body.
    require(not known['covered_body_classes_by_stabilizer'].get('6',0),'order-six overlap')
    if queue is None:queue=targets()
    accepted=combined(queue)
    require(len(images(x))==288 and len({y[24:] for y in orbit})==288,'non-six tie body')
    require(remaining[6]-extra[6]==len(queue),'residual order-six queue')
    unique=set()
    for i in accepted:
        orbit=images(queue[i])
        require(len(orbit)==96 and len({r[24:] for r in orbit})==96,
                'unexpected state or body stabilizer')
        require(min(orbit) not in unique,'duplicated order-six orbit')
        unique.add(min(orbit))
    extra[6]+=len(unique)
    # This additional complete family contains six fixed corners that
    # already occur above. Count them in the complete family only.
    from ledger import verify
    from model import corner_tree
    from six_collect import orbits
    record=verify(-1,(ROOT/'six-body33/ledger.txt.gz').read_bytes())
    body=bytes.fromhex(record[2])
    require(body==queue[33][24:],'wrong complete body')
    body_images={s[24:] for s in images(queue[33])}
    require(len(body_images)==96 and not body_images&selected,'body overlap')
    cs=sorted(corner_tree())
    sizes=Counter(r for r,p in orbits(queue[33],cs))
    fixed={cs[r]+body for r,n in sizes.items() if n==1}
    require(fixed=={queue[i] for i in accepted if queue[i][24:] in body_images}
            and len(fixed)==6,'incorrect fixed overlap')
    family=Counter(6//n for n in sizes.values())
    require(set(sizes.values())<={1,2,3,6},'unexpected orbit size')
    family_mass=sum(n*(48//k) for k,n in family.items())
    require(family_mass==len(body_images)*len(cs)//12,'new family mass')
    extra[6]-=len(fixed)
    # The two partial palette batches share one asymmetric edge orbit,
    # disjoint from the complete ledger set. Recheck actual words first.
    from palette_check import disjoint
    from six_generic_witnesses import samples as generic_samples
    generic=disjoint(generic_samples(),selected|body_images)
    extra[1]+=generic
    remaining.subtract(family)
    remaining.subtract(extra)
    require(min(remaining.values())>=0,'negative residual')
    added=sum(n*(48//k) for k,n in extra.items())
    outside=sum(n*(48//k) for k,n in remaining.items())
    require(outside+added+family_mass==base['unclassified_positions_mod_rotations'],'coverage mass mismatch')
    return dict(complete_families=base['covered_body_classes']+1,
        complete_family_positions=base['verified_within_23_positions_mod_rotations']+family_mass,
        order_six_words=len(accepted),order_six_in_new_family=len(fixed),
        generic_partial_classes=generic,generic_partial_positions=48*generic,
        additional_positions=added,within_23_mod_rotations=base['verified_within_23_positions_mod_rotations']+family_mass+added,
        unclassified_mod_rotations=outside,remaining_full_state_classes_by_stabilizer=dict(sorted(remaining.items())))


if __name__=='__main__': print(json.dumps(direct(),indent=2))
