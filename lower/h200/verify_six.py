"""Build one immutable order-six queue for all evidence and census checks."""
from contextlib import redirect_stdout
import io
import json

from direct_account import direct
from model import require
from order_six import ROOT, targets
from order_six_lean import emit
import six_witnesses
import six_half_witnesses
import six_mixed_witnesses
import six_multi_witnesses
import six_axis_witnesses


def main():
    q=tuple(targets())
    six_witnesses.verify(q)
    six_half_witnesses.verify(q)
    mixed=six_mixed_witnesses.verify(q)
    print('mixed sample additions',sorted(mixed))
    multi=six_multi_witnesses.verify(q)
    print('multi sample additions',len(multi))
    six_axis_witnesses.verify(q)
    import six_orient, six_orient_lean
    info=six_orient.audit(q,six_orient.build(q))
    info['solution_transports']=six_orient.test_transport(q,mixed)
    require(json.dumps(info,indent=2)+'\n'==(ROOT/'six-orient.json').read_text(),'orientation table changed')
    example=io.StringIO()
    with redirect_stdout(example):
        six_orient_lean.emit(q[0])
    require(example.getvalue()==(ROOT.parents[2]/'lean/Fto/Examples/LiftedZero.lean').read_text(),
            'changed target zero reduction')
    print('checked lifted orientations',info['orientations'],'in',info['groups'],'groups')
    summary=direct(q)
    require((json.dumps(summary,indent=2)+'\n').encode()==(ROOT/'direct-account.json').read_bytes(),
            'incorrect direct position counts')
    source=io.StringIO()
    with redirect_stdout(source):
        emit(q)
    require(source.getvalue().encode()==(ROOT.parents[2]/'lean/Fto/Examples/OrderSix.lean').read_bytes(),
            'order-six certificate changed')
    print('order-six words',summary['order_six_words'],'of',len(q),
          'total positions within 23',summary['within_23_mod_rotations'])


if __name__=='__main__':main()
